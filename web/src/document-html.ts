import { documentWarning } from "./document-warnings";
import DOMPurify from "dompurify";
import TurndownService from "turndown";
import { gfm } from "turndown-plugin-gfm";

const DOCUMENT_TAGS = [
  "a", "b", "blockquote", "br", "caption", "code", "del", "div", "em",
  "h1", "h2", "h3", "h4", "h5", "h6", "hr", "i", "img", "input", "li",
  "ol", "p", "pre", "s", "span", "strong", "sub", "sup", "table", "tbody",
  "td", "th", "thead", "tr", "ul",
];
const DOCUMENT_ATTRIBUTES = [
  "alt", "checked", "class", "colspan", "disabled", "href", "rowspan",
  "src", "start", "title", "type",
];
const EMBEDDED_IMAGE = /^data:image\/(?:png|jpeg|gif|webp|avif|bmp);base64,/i;

DOMPurify.addHook("uponSanitizeAttribute", (node, data) => {
  if (data.attrName === "src") {
    data.keepAttr = node.nodeName === "IMG" && EMBEDDED_IMAGE.test(data.attrValue);
  }
  if (node.nodeName === "INPUT" && data.attrName === "type") {
    data.keepAttr = data.attrValue === "checkbox";
  }
});

export function sanitizeDocumentHtml(html: string): string {
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: DOCUMENT_TAGS,
    ALLOWED_ATTR: DOCUMENT_ATTRIBUTES,
    ALLOW_DATA_ATTR: false,
    ALLOWED_URI_REGEXP: /^(?:(?:https?|mailto):|[^a-z]|[a-z+.-]+(?:[^a-z+.:\-]|$))/i,
  });
}

export function htmlToMarkdown(sourceHtml: string): { markdown: string; warnings: string[] } {
  const safeHtml = sanitizeDocumentHtml(sourceHtml);
  const parsed = new DOMParser().parseFromString(safeHtml, "text/html");
  const warnings: string[] = [];
  const service = new TurndownService({
    headingStyle: "atx",
    codeBlockStyle: "fenced",
    bulletListMarker: "-",
  });
  gfm(service);

  if (parsed.querySelector("img")) {
    warnings.push(documentWarning("image"));
    for (const image of parsed.querySelectorAll("img")) {
      image.replaceWith(parsed.createTextNode(image.alt ? `[Image: ${image.alt}]` : "[Image omitted]"));
    }
  }
  for (const code of parsed.querySelectorAll("pre.cleantext-code")) {
    const language = code.previousElementSibling;
    if (language?.matches("p.cleantext-code-language")) {
      code.setAttribute("title", language.textContent ?? "");
      language.remove();
    }
    code.querySelectorAll("br").forEach((lineBreak) => lineBreak.replaceWith("\n"));
  }
  service.addRule("cleantextCode", {
    filter: (node) => node.matches("pre.cleantext-code"),
    replacement(_content, node) {
      const text = node.textContent ?? "";
      const language = (node.getAttribute("title") ?? "").replace(/[`\r\n]/g, "");
      const width = Math.max(3, ...(text.match(/`+/g) ?? []).map((run) => run.length + 1));
      const fence = "`".repeat(width);
      return `\n\n${fence}${language}\n${text}\n${fence}\n\n`;
    },
  });
  service.addRule("cleantextEquation", {
    filter: (node) => node.matches("span.cleantext-equation"),
    replacement(_content, node) {
      return node.textContent ?? "";
    },
  });
  service.addRule("wordTables", {
    filter: "table",
    replacement(_content, node) {
      const rows = Array.from((node as HTMLTableElement).rows);
      const width = rows[0]?.cells.length;
      const hasHeader = rows[0] && Array.from(rows[0].cells).every((cell) => cell.tagName === "TH");
      const isComplex = node.querySelector("[rowspan], [colspan], caption, table, blockquote, pre, ol, ul");
      const hasMultipleParagraphs = rows.some((row) =>
        Array.from(row.cells).some((cell) => cell.querySelectorAll("p").length > 1),
      );
      if (!width || !hasHeader || isComplex || hasMultipleParagraphs || rows.some((row) => row.cells.length !== width)) {
        warnings.push(documentWarning("htmlTable"));
        return `\n\n${node.outerHTML}\n\n`;
      }
      const lines = rows.map((row) =>
        Array.from(row.cells).map((cell) =>
          service.turndown(cell.innerHTML).replace(/(\x60+)[^\n]*?\1|\$[^\n$]+\$|\|/g, (match) =>
            match === "|" ? "\\|" : match).replace(/\n+/g, "<br>"),
        ),
      );
      lines.splice(1, 0, Array<string>(width).fill("---"));
      return `\n\n${lines.map((line) => `| ${line.join(" | ")} |`).join("\n")}\n\n`;
    },
  });

  const markdown = service.turndown(parsed.body.innerHTML).trim();
  return { markdown: markdown ? `${markdown}\n` : "", warnings };
}
