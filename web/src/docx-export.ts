import { marked, type Token, type Tokens } from "marked";
import {
  AlignmentType,
  BorderStyle,
  HeadingLevel,
  Paragraph,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} from "docx";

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

function inlineRuns(tokens: Token[] | undefined): TextRun[] {
  const runs: TextRun[] = [];
  for (const token of tokens ?? []) {
    if (token.type === "text" && "tokens" in token && token.tokens) {
      runs.push(...inlineRuns(token.tokens));
    } else if (token.type === "text" || token.type === "escape") {
      runs.push(new TextRun({ text: token.text }));
    } else if (token.type === "strong" || token.type === "em" || token.type === "del" || token.type === "codespan") {
      runs.push(new TextRun({
        text: token.text,
        bold: token.type === "strong",
        italics: token.type === "em",
        strike: token.type === "del",
        font: token.type === "codespan" ? "Consolas" : undefined,
      }));
    } else if (token.type === "link") {
      runs.push(...inlineRuns(token.tokens ?? []));
      runs.push(new TextRun({ text: ` (${token.href})`, font: "Consolas" }));
    } else if (token.type === "image") {
      runs.push(new TextRun({ text: `[Image: ${token.text || "embedded resource"}]` }));
    } else if (token.type === "br") {
      runs.push(new TextRun({ break: 1 }));
    } else if ("tokens" in token && token.tokens) {
      runs.push(...inlineRuns(token.tokens));
    } else if ("text" in token && typeof token.text === "string") {
      runs.push(new TextRun({ text: token.text }));
    }
  }
  return runs;
}

function blockParagraph(token: Token, warnings: string[], listDepth = 0): Paragraph[] {
  if (token.type === "heading") {
    const levels = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3,
      HeadingLevel.HEADING_4, HeadingLevel.HEADING_5, HeadingLevel.HEADING_6];
    return [new Paragraph({ heading: levels[Math.max(0, Math.min(5, token.depth - 1))], children: inlineRuns(token.tokens ?? []) })];
  }
  if (token.type === "paragraph" || token.type === "text") {
    if (/\$\$?[\s\S]+?\$\$?/.test(token.text)) warnings.push("LaTeX math is preserved as text in browser DOCX output. Desktop export supports native OMML conversion.");
    return [new Paragraph({ children: inlineRuns(token.tokens) })];
  }
  if (token.type === "blockquote") {
    return (token.tokens ?? []).map((child) => new Paragraph({
      children: child.type === "paragraph" || child.type === "text" ? inlineRuns(child.tokens) : [],
      indent: { left: 360 },
      border: { left: { style: BorderStyle.SINGLE, size: 8, color: "738196", space: 8 } },
    }));
  }
  if (token.type === "code") {
    const output: Paragraph[] = [];
    if (token.lang) output.push(new Paragraph({
      style: "CleanTextCodeLanguage",
      text: token.lang,
    }));
    output.push(new Paragraph({
      style: "CleanTextCode",
      children: token.text.split("\n").map((line: string, index: number) =>
        new TextRun({ text: line, break: index ? 1 : undefined }),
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
      output.push(new Paragraph({
        children: inlineRuns(itemTokens),
        bullet: list.ordered ? undefined : { level },
        numbering: list.ordered ? { reference: "ordered", level } : undefined,
        indent: { left: 360 + level * 240 },
      }));
      for (const extra of itemBlocks.slice(1)) output.push(...blockParagraph(extra, warnings));
      for (const nested of (item.tokens ?? []).filter((child): child is Tokens.List => child.type === "list")) {
        output.push(...blockParagraph(nested, warnings, listDepth + 1));
      }
    }
    return output;
  }
  if (token.type === "hr") return [new Paragraph({ thematicBreak: true })];
  if (token.type === "space") return [new Paragraph("")];
  if (token.type === "html") {
    warnings.push("Raw HTML is not executed or imported into browser DOCX output.");
    return [new Paragraph({ text: plainText(token.text) })];
  }
  return [];
}

function tableFromToken(token: Tokens.Table): Table {
  const border = { style: BorderStyle.SINGLE, size: 4, color: "CBD3DC" };
  const borders = { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border };
  const rows = [token.header, ...token.rows].map((row, rowIndex) => new TableRow({
    tableHeader: rowIndex === 0,
    children: row.map((cell) => new TableCell({
      children: [new Paragraph({ children: inlineRuns(cell.tokens), alignment: AlignmentType.LEFT })],
      width: { size: Math.floor(100 / Math.max(1, row.length)), type: WidthType.PERCENTAGE },
      shading: rowIndex === 0 ? { fill: "F1F4F7" } : undefined,
    })),
  }));
  return new Table({ rows, width: { size: 100, type: WidthType.PERCENTAGE }, borders });
}

export async function generateDocx(markdown: string): Promise<{ blob: Blob; warnings: string[] }> {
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
    if (token.type === "table") body.push(tableFromToken(token as Tokens.Table));
    else body.push(...blockParagraph(token, warnings));
  }
  const { Document, Packer } = await import("docx");
  const document = new Document({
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
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 360 + level * 240, hanging: 180 } } },
        })),
      }],
    },
    sections: [{ children: body }],
  });
  return { blob: await Packer.toBlob(document), warnings };
}
