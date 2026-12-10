import { marked, type Token, type Tokens } from "marked";
import type { Paragraph, Table, TextRun } from "docx";

function plainText(markdown: string): string {
  return marked.lexer(markdown).map((token) => {
    if (token.type === "code") return token.text;
    if (token.type === "list") {
      const list = token as Tokens.List;
      return list.items.map((item, index) => `${list.ordered ? `${index + 1}.` : "-"} ${item.text}`).join("\n");
    }
    if (token.type === "html") return token.text.replace(/<[^>]*>/g, "");
    if ("text" in token && typeof token.text === "string") return token.text;
    if ("tokens" in token && token.tokens) return token.tokens.map((child) => "text" in child ? child.text : "").join("");
    return "";
  }).filter(Boolean).join("\n\n");
}

type DocxModule = typeof import("docx");

function inlineRuns(tokens: Token[] | undefined, docx: DocxModule): TextRun[] {
  const runs: TextRun[] = [];
  for (const token of tokens ?? []) {
    if (token.type === "text" && "tokens" in token && token.tokens) {
      runs.push(...inlineRuns(token.tokens, docx));
    } else if (token.type === "text" || token.type === "escape") {
      runs.push(new docx.TextRun({ text: token.text }));
    } else if (token.type === "strong" || token.type === "em" || token.type === "del" || token.type === "codespan") {
      runs.push(new docx.TextRun({
        text: token.text,
        bold: token.type === "strong",
        italics: token.type === "em",
        strike: token.type === "del",
        font: token.type === "codespan" ? "Consolas" : undefined,
      }));
    } else if (token.type === "link") {
      runs.push(...inlineRuns(token.tokens ?? [], docx));
      runs.push(new docx.TextRun({ text: ` (${token.href})`, font: "Consolas" }));
    } else if (token.type === "image") {
      runs.push(new docx.TextRun({ text: `[Image: ${token.text || "embedded resource"}]` }));
    } else if (token.type === "br") {
      runs.push(new docx.TextRun({ break: 1 }));
    } else if ("tokens" in token && token.tokens) {
      runs.push(...inlineRuns(token.tokens, docx));
    } else if ("text" in token && typeof token.text === "string") {
      runs.push(new docx.TextRun({ text: token.text }));
    }
  }
  return runs;
}

function blockParagraph(token: Token, warnings: string[], docx: DocxModule, listDepth = 0): Paragraph[] {
  if (token.type === "heading") {
    const levels = [docx.HeadingLevel.HEADING_1, docx.HeadingLevel.HEADING_2, docx.HeadingLevel.HEADING_3,
      docx.HeadingLevel.HEADING_4, docx.HeadingLevel.HEADING_5, docx.HeadingLevel.HEADING_6];
    return [new docx.Paragraph({ heading: levels[Math.max(0, Math.min(5, token.depth - 1))], children: inlineRuns(token.tokens ?? [], docx) })];
  }
  if (token.type === "paragraph" || token.type === "text") {
    if (/\$\$?[\s\S]+?\$\$?/.test(token.text)) warnings.push("LaTeX math is preserved as text in browser DOCX output. Desktop export supports native OMML conversion.");
    return [new docx.Paragraph({ children: inlineRuns(token.tokens, docx) })];
  }
  if (token.type === "blockquote") {
    return (token.tokens ?? []).map((child) => new docx.Paragraph({
      children: child.type === "paragraph" || child.type === "text" ? inlineRuns(child.tokens, docx) : [],
      indent: { left: 360 },
      border: { left: { style: docx.BorderStyle.SINGLE, size: 8, color: "738196", space: 8 } },
    }));
  }
  if (token.type === "code") {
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
    const output: Paragraph[] = [];
    const list = token as Tokens.List;
    for (const item of list.items) {
      const level = Math.min(listDepth, 8);
      const itemBlocks = (item.tokens ?? []).filter((child) => child.type !== "list");
      const first = itemBlocks[0];
      const itemTokens = first && (first.type === "paragraph" || first.type === "text") ? first.tokens : [];
      output.push(new docx.Paragraph({
        children: inlineRuns(itemTokens, docx),
        bullet: list.ordered ? undefined : { level },
        numbering: list.ordered ? { reference: "ordered", level } : undefined,
        indent: { left: 360 + level * 240 },
      }));
      for (const extra of itemBlocks.slice(1)) output.push(...blockParagraph(extra, warnings, docx));
      for (const nested of (item.tokens ?? []).filter((child): child is Tokens.List => child.type === "list")) {
        output.push(...blockParagraph(nested, warnings, docx, listDepth + 1));
      }
    }
    return output;
  }
  if (token.type === "hr") return [new docx.Paragraph({ thematicBreak: true })];
  if (token.type === "space") return [new docx.Paragraph("")];
  if (token.type === "html") {
    warnings.push("Raw HTML is not executed or imported into browser DOCX output.");
    return [new docx.Paragraph({ text: plainText(token.text) })];
  }
  return [];
}

function tableFromToken(token: Tokens.Table, docx: DocxModule): Table {
  const border = { style: docx.BorderStyle.SINGLE, size: 4, color: "CBD3DC" };
  const borders = { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border };
  const rows = [token.header, ...token.rows].map((row, rowIndex) => new docx.TableRow({
    tableHeader: rowIndex === 0,
    children: row.map((cell) => new docx.TableCell({
      children: [new docx.Paragraph({ children: inlineRuns(cell.tokens, docx), alignment: docx.AlignmentType.LEFT })],
      width: { size: Math.floor(100 / Math.max(1, row.length)), type: docx.WidthType.PERCENTAGE },
      shading: rowIndex === 0 ? { fill: "F1F4F7" } : undefined,
    })),
  }));
  return new docx.Table({ rows, width: { size: 100, type: docx.WidthType.PERCENTAGE }, borders });
}

export async function generateDocx(markdown: string): Promise<{ blob: Blob; warnings: string[] }> {
  const docx = await import("docx");
  const warnings: string[] = [];
  if (/!\[[^\]]*\]\([^)]+\)/.test(markdown)) {
    warnings.push("Images are represented by their alt text in browser DOCX output. Use desktop export for embedded image resources.");
  }
  if (/\$\$?[\s\S]+?\$\$?/.test(markdown)) {
    warnings.push("LaTeX formulas remain text in browser DOCX output. Desktop export supports native OMML conversion.");
  }
  if (/\]\(\s*(?:javascript|data|vbscript):/i.test(markdown)) {
    warnings.push("Unsafe link targets are shown as text and are not made clickable.");
  }
  const body: Array<Paragraph | Table> = [];
  for (const token of marked.lexer(markdown)) {
    if (token.type === "table") body.push(tableFromToken(token as Tokens.Table, docx));
    else body.push(...blockParagraph(token, warnings, docx));
  }
  const document = new docx.Document({
    styles: {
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
