import { documentWarning } from "./document-warnings";
import type { Token, Tokens } from "marked";
import { BLOCK_MATH, documentTokens, INLINE_MATH, normalizedTable } from "./document-markdown";
import { validateDocxArchive } from "./zip-safety";

export type SourceFormat = "md" | "txt" | "docx" | "doc";
export type TargetFormat = "md" | "txt" | "docx";
export type ConversionMode = "faithful" | "smart" | "agent-ready";
export type ConversionAction = "import" | "convert";

export interface ConversionRequest {
  id: number;
  action: ConversionAction;
  sourceFormat: SourceFormat;
  targetFormat: TargetFormat;
  mode: ConversionMode;
  text?: string;
  bytes?: ArrayBuffer;
}

export interface ConversionResponse {
  id: number;
  ok: boolean;
  text?: string;
  html?: string;
  blob?: Blob;
  format?: TargetFormat;
  warnings: string[];
  error?: string;
}

export function textToMarkdown(text: string, mode: ConversionMode): string {
  const normalized = text.replace(/\r\n?/g, "\n");
  if (mode === "faithful") return normalized;

  const lines = normalized.split("\n");
  const output: string[] = [];
  let fence: string | undefined;
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    const current = line.trim();
    const delimiter = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (fence) {
      output.push(line);
      if (delimiter && delimiter[1].startsWith(fence) && !delimiter[2].trim()) {
        fence = undefined;
      }
      continue;
    }
    if (delimiter) {
      fence = delimiter[1];
      output.push(line);
      continue;
    }
    if (!current || /^(?: {4}|\t)/.test(line)) {
      output.push(line);
      continue;
    }

    const numbered = current.match(/^(\d+(?:\.\d+)*)([.)、])\s+(.+)$/);
    if (numbered) {
      const [, number, marker, title] = numbered;
      const previous = index > 0 ? lines[index - 1].trim().match(/^(\d+)[.)]\s+/) : null;
      const next = lines[index + 1]?.trim().match(/^(\d+)[.)]\s+/) ?? null;
      const continuesList = marker !== "、" && number.includes(".") === false && (
        (previous !== null && Number(previous[1]) + 1 === Number(number)) ||
        (next !== null && Number(number) + 1 === Number(next[1]))
      );
      if (continuesList || /[。.!！？?]$/.test(title)) {
        output.push(line);
      } else {
        const level = Math.min(6, number.split(".").length);
        output.push(`${"#".repeat(level)} ${title}`);
      }
      continue;
    }

    const bullet = current.match(/^[-+*•]\s+(.+)$/);
    output.push(bullet ? `${" ".repeat(line.length - line.trimStart().length)}- ${bullet[1]}` : line);
  }
  return output.join("\n");
}

type Literal = (token: Token, text: string) => string;

function inlineText(tokens: Token[] | undefined, protect: Literal): string {
  return (tokens ?? []).map((token) => {
    if (token.type === INLINE_MATH) return protect(token, token.raw);
    if (token.type === "codespan") return protect(token, token.text);
    if (token.type === "link") return `${inlineText(token.tokens ?? [], protect)} (${token.href})`;
    if (token.type === "image") return `Image: ${token.text || token.href}`;
    if (token.type === "br") return "\n";
    if ("tokens" in token && token.tokens) return inlineText(token.tokens, protect);
    if ("text" in token && typeof token.text === "string") return token.text;
    return "";
  }).join("");
}

function blockText(token: Token, protect: Literal): string {
  if (token.type === BLOCK_MATH) return protect(token, token.raw.trimEnd());
  if (token.type === "code") return protect(token, token.text);
  if (token.type === "list") {
    const list = token as Tokens.List;
    return list.items.map((item, index) => {
      const marker = list.ordered ? `${Number(list.start ?? 1) + index}.` : "-";
      return `${marker} ${(item.tokens ?? []).map((child) => blockText(child, protect)).join(" ").trim()}`;
    }).join("\n");
  }
  if (token.type === "table") {
    const table = token as Tokens.Table;
    const rows = [table.header, ...table.rows];
    // Treat a delimiter as data. Trimming a tab erases the empty cell it
    // delimits, including at the very beginning and end of a document.
    const delimiter = protect(token, "\t");
    return rows.map((row) => row.map((cell) => inlineText(cell.tokens, protect)).join(delimiter)).join("\n");
  }
  if (token.type === "blockquote") return (token.tokens ?? []).map((child) => blockText(child, protect)).join("\n");
  if (token.type === "hr") return "---";
  if (token.type === "html") return token.text.replace(/<[^>]*>/g, "");
  if (token.type === "space") return "";
  if ("tokens" in token && token.tokens) return inlineText(token.tokens, protect);
  if ("text" in token && typeof token.text === "string") return token.text;
  return "";
}

export function stripMarkdown(markdown: string, protect: Literal = (_, value) => value): string {
  return documentTokens(markdown).map((child) => blockText(child, protect)).filter(Boolean).join("\n\n")
    .replace(/ +\n/g, "\n").replace(/\n{3,}/g, "\n\n").replace(/^[ \n]+|[ \n]+$/g, "");
}

export function cleanText(text: string, protect?: Literal): string {
  return stripMarkdown(text, protect)
    .split("\n")
    .filter((line) => !/^\s*(?:-{3,}|_{3,}|\*{3,})\s*$/.test(line))
    .map((line) => line.replace(/ +$/g, ""))
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .replace(/^[ \n]+|[ \n]+$/g, "");
}

// Keep literal spans intact when subsequent rules strip emoji and wrappers.
// Use the original source slices so Markdown outside those spans stays exact.
function protectBlock(token: Token, protect: Literal): string {
  if (token.type === "code" || token.type === BLOCK_MATH || token.type === INLINE_MATH || token.type === "codespan") {
    return protect(token, token.raw.trimEnd()) + (token.raw.match(/\s+$/)?.[0] ?? "");
  }
  const children = token.type === "list" ? token.items as Tokens.ListItem[]
    : token.type === "table" ? [token.header, ...token.rows].flatMap((row: Tokens.TableCell[]) => row.flatMap((cell) => cell.tokens))
      : "tokens" in token ? token.tokens : undefined;
  let cursor = 0;
  let result = "";
  for (const child of children ?? []) {
    const start = token.raw.indexOf(child.raw, cursor);
    if (start < 0) continue;
    result += token.raw.slice(cursor, start) + protectBlock(child, protect);
    cursor = start + child.raw.length;
  }
  return result + token.raw.slice(cursor);
}

/** Clean structural noise without flattening headings, lists, tables or code. */
export function cleanMarkdown(text: string, protect?: Literal): string {
  const source = text.replace(/\r\n?/g, "\n");
  let cursor = 0;
  let retained = 0;
  let result = "";
  for (const token of documentTokens(source)) {
    const start = source.indexOf(token.raw, cursor);
    if (start < 0) continue;
    cursor = start + token.raw.length;
    if (!protect && token.type !== "hr" && token.type !== "table") continue;
    result += source.slice(retained, start);
    if (token.type === "table") {
      const table = normalizedTable(token as Tokens.Table);
      result += protect ? protectBlock({ ...token, raw: table }, protect) : table;
    } else if (token.type !== "hr" && protect) {
      result += protectBlock(token, protect);
    }
    retained = cursor;
  }
  return (result + source.slice(retained)).trimEnd();
}

function repairTables(source: string): string {
  const normalized = source.replace(/\r\n?/g, "\n");
  let cursor = 0;
  let result = "";
  for (const token of documentTokens(normalized)) {
    const start = normalized.indexOf(token.raw, cursor);
    if (start < 0) continue;
    result += normalized.slice(cursor, start) + (token.type === "table" ? normalizedTable(token as Tokens.Table) : token.raw);
    cursor = start + token.raw.length;
  }
  return result + normalized.slice(cursor);
}

export async function handleConversion(request: ConversionRequest): Promise<ConversionResponse> {
  const warnings: string[] = [];
  try {
    if (request.sourceFormat === "doc") {
      return { id: request.id, ok: false, warnings, error: "Legacy .doc conversion is available in the desktop app." };
    }

    const source = request.text ?? "";
    if (request.sourceFormat === "docx") {
      if (!request.bytes) throw new Error("The DOCX file could not be read.");
      validateDocxArchive(request.bytes);
      const [{ default: mammoth }, { prepareWordEquations }] = await Promise.all([
        import("mammoth"), import("./docx-import"),
      ]);
      const bytes = prepareWordEquations(request.bytes, warnings);
      const input = typeof Buffer === "undefined"
        ? { arrayBuffer: bytes }
        : { arrayBuffer: bytes, buffer: Buffer.from(bytes) };
      const imported = await mammoth.convertToHtml(
        input,
        {
          externalFileAccess: false,
          includeEmbeddedStyleMap: false,
          styleMap: [
            "r.CleanTextEquation => span.cleantext-equation:fresh",
            "r.CleanTextInlineCode => code:fresh",
            "p[style-name='CleanText Code'] => pre.cleantext-code:fresh",
            "p[style-name='CleanText Code Language'] => p.cleantext-code-language:fresh",
          ],
          convertImage: mammoth.images.imgElement(async () => ({ src: "" })),
        },
      );
      // Mammoth messages can include user-supplied style names and values.
      warnings.push(documentWarning("import"));
      return { id: request.id, ok: true, html: imported.value, warnings };
    }

    if (request.action === "import") {
      return { id: request.id, ok: true, text: source, format: "md", warnings };
    }

    let output = source;
    if (request.targetFormat === "md") {
      if (request.sourceFormat === "txt") output = textToMarkdown(source, request.mode);
      if (request.mode !== "faithful") output = repairTables(output);
    } else if (request.targetFormat === "txt") {
      output = request.sourceFormat === "md" ? stripMarkdown(source) : source;
    } else {
      const { generateDocx } = await import("./docx-export");
      const generated = await generateDocx(source);
      warnings.push(...generated.warnings);
      return { id: request.id, ok: true, blob: generated.blob, format: "docx", warnings };
    }
    if (request.mode === "agent-ready" && request.sourceFormat === "txt" && request.targetFormat === "md") {
      warnings.push("Agent-ready structure recognition is deterministic and does not rewrite document meaning.");
    }
    return { id: request.id, ok: true, text: output, format: request.targetFormat, warnings };
  } catch (error) {
    return {
      id: request.id,
      ok: false,
      warnings,
      error: error instanceof Error ? error.message : "The document could not be converted.",
    };
  }
}
