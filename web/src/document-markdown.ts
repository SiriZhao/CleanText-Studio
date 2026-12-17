import { scanTables } from "./structure";
import { Marked, type Token, type TokenizerAndRendererExtension, type Tokens } from "marked";

export const INLINE_MATH = "cleantext-math-inline";
export const BLOCK_MATH = "cleantext-math-block";
export type MathRenderer = (source: string, display: boolean) => string;

const inline = /^(?:\$(?![$\s])((?:\\[^\n]|[^$\n\\])+?)(?<!\s)\$(?!\d)|\\\(((?:\\[^\n]|[^\\\n])+?)\\\))/;
const block = /^(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\])(?:[ \t]*\n|$)/;

function equation(level: "block" | "inline", render?: MathRenderer): TokenizerAndRendererExtension {
  const display = level === "block";
  const name = display ? BLOCK_MATH : INLINE_MATH;
  return {
    name, level,
    start(source) {
      const dollar = source.indexOf(display ? "$$" : "$");
      const slash = source.indexOf(display ? "\\[" : "\\(");
      return dollar < 0 ? slash : slash < 0 ? dollar : Math.min(dollar, slash);
    },
    tokenizer(source) {
      const match = (display ? block : inline).exec(source);
      if (match) return { type: name, raw: match[0], text: (match[1] ?? match[2]).trim() };
    },
    renderer(token) { return render?.(token.text, display) ?? false; },
  };
}

function aligned(value: string): Tokens.TableCell["align"] {
  if (value.startsWith(":")) return value.endsWith(":") ? "center" : "left";
  return value.endsWith(":") ? "right" : null;
}


type TableRange = ReturnType<typeof scanTables>[number];

/** Match suffixes passed by Marked to the Rust scanner's UTF-8 independent
 * line ranges. Nested blockquotes/lists have their own, shortened source. */
function tableExtension(source: string): TokenizerAndRendererExtension {
  const tables = scanTables(source);
  const ranges = new Map<number, { raw: string; table: TableRange }>();
  let line = 0;
  let offset = 0;
  const seek = (index: number) => {
    while (line < index) {
      const end = source.indexOf("\n", offset);
      offset = end < 0 ? source.length : end + 1;
      line++;
    }
    return offset;
  };
  for (const table of tables) {
    const start = seek(table.start);
    const raw = source.slice(start, seek(table.end));
    ranges.set(start, { raw, table });
  }
  const starts = Array.from(ranges.keys());
  return {
    name: "cleantext-table",
    level: "block",
    start(remaining) {
      // Split a paragraph if the next line starts a recovered table.
      const begin = source.length - remaining.length;
      let left = 0;
      let right = starts.length;
      while (left < right) {
        const pivot = (left + right) >>> 1;
        if (starts[pivot] < begin) left = pivot + 1;
        else right = pivot;
      }
      if (left < starts.length) return starts[left] - begin;
    },
    tokenizer(remaining) {
      const match = ranges.get(source.length - remaining.length);
      if (!match || !remaining.startsWith(match.raw)) return;
      const { raw, table } = match;
      const [header, ...body] = table.rows;
      const separator = table.kind === "markdown" && !table.recovered ? body.shift() : undefined;
      if (!header?.length || (separator && separator.length !== header.length) || body.some((row) => row.length !== header.length)) {
        return { type: "code", raw, text: raw.trimEnd(), irregularTable: true };
      }
      const align = header.map((_, i) => separator ? aligned(separator[i]) : null);
      const tokenize = (row: string[], isHeader = false) => row.map((text, i) => ({
        text, header: isHeader, align: align[i], tokens: this.lexer.inline(text),
      }));
      return {
        type: "table", raw, align, header: tokenize(header, true), rows: body.map((row) => tokenize(row)),
        recovered: table.recovered, kind: table.kind,
      };
    },
  };
}

/** One set of math and table boundaries for cleanup, preview, TXT and DOCX. */
export function createDocumentMarkdown(source: string, render?: MathRenderer): Marked {
  return new Marked({ gfm: true, breaks: false, async: false }, {
    extensions: [tableExtension(source.replace(/\r\n?/g, "\n")), equation("block", render), equation("inline", render)],
  });
}

export function documentTokens(source: string): Token[] {
  return createDocumentMarkdown(source).lexer(source);
}

function escapeCellPipes(source: string, tokens: Token[]): string {
  if (!source.includes("|")) return source;
  const escape = (text: string) => text.replace(/(?<!\\)\|/g, "\\|");
  let output = "";
  let cursor = 0;
  for (const token of tokens) {
    const start = source.indexOf(token.raw, cursor);
    if (start < 0) continue;
    output += escape(source.slice(cursor, start));
    if (token.type === "codespan" || token.type === INLINE_MATH) output += token.raw;
    else if ("tokens" in token && token.tokens) output += escapeCellPipes(token.raw, token.tokens);
    else output += escape(token.raw);
    cursor = start + token.raw.length;
  }
  return output + escape(source.slice(cursor));
}

export function normalizedTable(token: Tokens.Table): string {
  if ("kind" in token && token.kind !== "markdown") {
    const lines = [token.header, ...token.rows].map((row) =>
      "| " + row.map((cell) => escapeCellPipes(cell.text, cell.tokens)).join(" | ") + " |",
    );
    lines.splice(1, 0, "|" + " --- |".repeat(token.header.length));
    return lines.join("\n") + (token.raw.match(/\n+$/)?.[0] ?? "");
  }
  if (!("recovered" in token && token.recovered)) return token.raw;
  const offset = token.raw.indexOf("\n") + 1;
  return token.raw.slice(0, offset) + "|" + " --- |".repeat(token.header.length) + "\n" + token.raw.slice(offset);
}
