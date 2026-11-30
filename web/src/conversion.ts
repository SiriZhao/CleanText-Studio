import { marked, type Token, type Tokens } from "marked";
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

marked.setOptions({ gfm: true, breaks: false, async: false });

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

function inlineText(tokens: Token[] | undefined): string {
  return (tokens ?? []).map((token) => {
    if (token.type === "link") return `${inlineText(token.tokens ?? [])} (${token.href})`;
    if (token.type === "image") return `Image: ${token.text || token.href}`;
    if (token.type === "br") return "\n";
    if ("tokens" in token && token.tokens) return inlineText(token.tokens);
    if ("text" in token && typeof token.text === "string") return token.text;
    return "";
  }).join("");
}

function blockText(token: Token): string {
  if (token.type === "code") return token.text;
  if (token.type === "list") {
    const list = token as Tokens.List;
    return list.items.map((item, index) => {
      const marker = list.ordered ? `${Number(list.start ?? 1) + index}.` : "-";
      return `${marker} ${(item.tokens ?? []).map(blockText).join(" ").trim()}`;
    }).join("\n");
  }
  if (token.type === "table") {
    const table = token as Tokens.Table;
    const rows = [table.header, ...table.rows];
    return rows.map((row) => row.map((cell) => inlineText(cell.tokens)).join("\t")).join("\n");
  }
  if (token.type === "blockquote") return (token.tokens ?? []).map(blockText).join("\n");
  if (token.type === "hr") return "---";
  if (token.type === "html") return token.text.replace(/<[^>]*>/g, "");
  if (token.type === "space") return "";
  if ("tokens" in token && token.tokens) return inlineText(token.tokens);
  if ("text" in token && typeof token.text === "string") return token.text;
  return "";
}

export function stripMarkdown(markdown: string): string {
  return marked.lexer(markdown).map(blockText).filter(Boolean).join("\n\n")
    .replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}

export function cleanText(text: string): string {
  return stripMarkdown(text)
    .split("\n")
    .filter((line) => !/^\s*(?:-{3,}|_{3,}|\*{3,})\s*$/.test(line))
    .map((line) => line.replace(/[ \t]+$/g, ""))
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

/** Clean structural noise without flattening headings, lists, tables or code. */
export function cleanMarkdown(text: string): string {
  const source = text.replace(/\r\n?/g, "\n");
  let cursor = 0;
  let retained = 0;
  let result = "";
  for (const token of marked.lexer(source)) {
    const start = source.indexOf(token.raw, cursor);
    if (start < 0) continue;
    cursor = start + token.raw.length;
    if (token.type !== "hr") continue;
    result += source.slice(retained, start);
    retained = cursor;
  }
  return (result + source.slice(retained)).trimEnd();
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
      const { default: mammoth } = await import("mammoth");
      const input = typeof Buffer === "undefined"
        ? { arrayBuffer: request.bytes }
        : { arrayBuffer: request.bytes, buffer: Buffer.from(request.bytes) };
      const imported = await mammoth.convertToHtml(
        input,
        {
          externalFileAccess: false,
          includeEmbeddedStyleMap: false,
          styleMap: [
            "p[style-name='CleanText Code'] => pre.cleantext-code:fresh",
            "p[style-name='CleanText Code Language'] => p.cleantext-code-language:fresh",
          ],
          convertImage: mammoth.images.imgElement(async () => ({ src: "" })),
        },
      );
      for (const message of imported.messages) warnings.push(message.message);
      if (imported.messages.length) warnings.push("Some Word styles or objects were simplified during browser import.");
      warnings.push("Browser DOCX import may simplify native OMML equations, headers, footers, comments, and text boxes.");
      return { id: request.id, ok: true, html: imported.value, warnings };
    }

    if (request.action === "import") {
      return { id: request.id, ok: true, text: source, format: "md", warnings };
    }

    let output = source;
    if (request.targetFormat === "md") {
      if (request.sourceFormat === "txt") output = textToMarkdown(source, request.mode);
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
