import { documentWarning } from "./document-warnings";
import { type Token, type Tokens } from "marked";
import * as docx from "docx";
import type { Paragraph, ParagraphChild, Table } from "docx";
import { documentTokens, BLOCK_MATH, INLINE_MATH } from "./document-markdown";
import { nativeEquation } from "./docx-math";

interface Context {
  warnings: string[];
  location: string;
}

type Style = Pick<docx.IRunOptions, "bold" | "italics" | "strike">;

function inlineRuns(tokens: Token[] | undefined, context: Context, style: Style = {}): ParagraphChild[] {
  const runs: ParagraphChild[] = [];
  for (const token of tokens ?? []) {
    if (token.type === INLINE_MATH || token.type === BLOCK_MATH) {
      const native = nativeEquation(token.text, token.type === BLOCK_MATH);
      if (native) runs.push(native);
      else {
        context.warnings.push(documentWarning("formula", context.location));
        runs.push(new docx.TextRun({ text: token.raw.trimEnd(), style: "CleanTextEquation" }));
      }
    } else if (token.type === "strong" || token.type === "em" || token.type === "del") {
      const key = token.type === "strong" ? "bold" : token.type === "em" ? "italics" : "strike";
      runs.push(...inlineRuns(token.tokens, context, { ...style, [key]: true }));
    } else if (token.type === "codespan") {
      runs.push(new docx.TextRun({ ...style, text: token.text, style: "CleanTextInlineCode" }));
    } else if (token.type === "link") {
      // Keep the destination inert unless it uses an explicitly permitted protocol.
      if (/^(?:https?:\/\/|mailto:)/i.test(token.href) && !/[\s\u0000-\u001f]/.test(token.href)) {
        runs.push(new docx.ExternalHyperlink({
          link: token.href,
          children: inlineRuns(token.tokens, context, style),
        }));
      } else {
        runs.push(...inlineRuns(token.tokens, context, style));
        runs.push(new docx.TextRun({ text: " (" + token.href + ")" }));
        context.warnings.push(documentWarning("link", context.location));
      }
    } else if (token.type === "image") {
      context.warnings.push(documentWarning("image", context.location));
      runs.push(new docx.TextRun({ text: "[Image: " + (token.text || "embedded resource") + "]" }));
    } else if (token.type === "br" || (token.type === "html" && /^<br\s*\/?>$/i.test(token.text))) {
      runs.push(new docx.TextRun({ break: 1 }));
    } else if ("tokens" in token && token.tokens) {
      runs.push(...inlineRuns(token.tokens, context, style));
    } else if ("text" in token && typeof token.text === "string") {
      runs.push(new docx.TextRun({ ...style, text: token.text }));
    }
  }
  return runs;
}

function blockParagraph(token: Token, context: Context, listDepth = 0): (Paragraph | Table)[] {
  if (token.type === "table") return [tableFromToken(token as Tokens.Table, context)];
  if (token.type === BLOCK_MATH) return [new docx.Paragraph({
    children: inlineRuns([token], context), alignment: docx.AlignmentType.CENTER,
  })];
  if (token.type === "heading") {
    const levels = [docx.HeadingLevel.HEADING_1, docx.HeadingLevel.HEADING_2, docx.HeadingLevel.HEADING_3,
      docx.HeadingLevel.HEADING_4, docx.HeadingLevel.HEADING_5, docx.HeadingLevel.HEADING_6];
    return [new docx.Paragraph({ heading: levels[Math.max(0, Math.min(5, token.depth - 1))], children: inlineRuns(token.tokens ?? [], context) })];
  }
  if (token.type === "paragraph" || token.type === "text") {
    return [new docx.Paragraph({ children: inlineRuns(token.tokens, context) })];
  }

  if (token.type === "blockquote") {
    return (token.tokens ?? []).flatMap((child: Token) =>
      child.type === "paragraph" || child.type === "text"
        ? [new docx.Paragraph({
          children: inlineRuns(child.tokens, context), indent: { left: 360 },
          border: { left: { style: docx.BorderStyle.SINGLE, size: 8, color: "738196", space: 8 } },
        })]
        : blockParagraph(child, context, listDepth));
  }
  if (token.type === "code") {
    if ("irregularTable" in token) context.warnings.push(documentWarning("table", context.location));
    const output: Paragraph[] = [];
    if (token.lang) output.push(new docx.Paragraph({
      style: "CleanTextCodeLanguage",
      text: token.lang,
    }));
    output.push(new docx.Paragraph({
      style: "CleanTextCode",
      children: token.text.split("\n").map((line: string, index: number) =>
        new docx.TextRun({ text: line, break: index ? 1 : undefined }),
      ),
      shading: { fill: "F1F4F7" },
    }));
    return output;
  }
  if (token.type === "list") {
    const output: (Paragraph | Table)[] = [];
    const list = token as Tokens.List;
    for (const item of list.items) {
      const level = Math.min(listDepth, 8);
      const [first, ...rest] = item.tokens;
      const hasLabel = first && (first.type === "paragraph" || first.type === "text");
      output.push(new docx.Paragraph({
        children: hasLabel ? inlineRuns(first.tokens, context) : [],
        bullet: list.ordered ? undefined : { level },
        numbering: list.ordered ? { reference: "ordered", level } : undefined,
        indent: { left: 360 + level * 240 },
      }));
      for (const extra of hasLabel ? rest : item.tokens) {
        output.push(...blockParagraph(extra, context, listDepth + 1));
      }
    }
    return output;
  }
  if (token.type === "hr") return [new docx.Paragraph({ thematicBreak: true })];
  if (token.type === "space") return [new docx.Paragraph("")];
  if (token.type === "html") {
    context.warnings.push(documentWarning("html", context.location));
    return [new docx.Paragraph({ text: token.raw })];
  }
  return [];
}

function tableFromToken(token: Tokens.Table, context: Context): Table {
  const border = { style: docx.BorderStyle.SINGLE, size: 4, color: "CBD3DC" };
  const borders = { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border };
  const rows = [token.header, ...token.rows].map((row, rowIndex) => new docx.TableRow({
    tableHeader: rowIndex === 0,
    children: row.map((cell, columnIndex) => new docx.TableCell({
      children: [new docx.Paragraph({ children: inlineRuns(cell.tokens, {
        ...context, location: context.location + " R" + (rowIndex + 1) + "C" + (columnIndex + 1),
      }), alignment: cell.align ?? docx.AlignmentType.LEFT })],
      width: { size: Math.floor(100 / Math.max(1, row.length)), type: docx.WidthType.PERCENTAGE },
      shading: rowIndex === 0 ? { fill: "F1F4F7" } : undefined,
    })),
  }));
  return new docx.Table({ rows, width: { size: 100, type: docx.WidthType.PERCENTAGE }, borders });
}

export async function generateDocx(markdown: string): Promise<{ blob: Blob; warnings: string[] }> {
  const warnings: string[] = [];
  const body: Array<Paragraph | Table> = [];
  for (const [index, token] of documentTokens(markdown).entries()) {
    body.push(...blockParagraph(token, { warnings, location: "B" + (index + 1) }));
  }
  const document = new docx.Document({
    styles: {
      characterStyles: [
        { id: "CleanTextInlineCode", name: "CleanText Inline Code", run: { font: "Consolas" } },
        { id: "CleanTextEquation", name: "CleanText Equation" },
      ],
      paragraphStyles: [
        {
          id: "CleanTextCode",
          name: "CleanText Code",
          basedOn: "Normal",
          run: { font: "Consolas", size: 20 },
          paragraph: { spacing: { after: 0 }, indent: { left: 360 } },
        },
        {
          id: "CleanTextCodeLanguage",
          name: "CleanText Code Language",
          basedOn: "Normal",
          run: { italics: true, color: "687789", size: 18 },
          paragraph: { spacing: { after: 60 } },
        },
      ],
    },
    numbering: {
      config: [{
        reference: "ordered",
        levels: Array.from({ length: 9 }, (_, level) => ({
          level,
          format: "decimal" as const,
          text: `%${level + 1}.`,
          alignment: docx.AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 360 + level * 240, hanging: 180 } } },
        })),
      }],
    },
    sections: [{ children: body }],
  });
  return { blob: await docx.Packer.toBlob(document), warnings };
}
