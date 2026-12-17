import { useMemo } from "react";
import { createDocumentMarkdown } from "../document-markdown";
import DOMPurify from "dompurify";
import katex from "katex";
import "katex/dist/katex.min.css";

function tablePreview(html: string): string {
  // Word import retains non-rectangular tables as HTML. Only admit inert
  // table structure. A colspan or rowspan is not recoverable from flat text.
  if (!/^\s*<table(?:\s|>)/i.test(html)) return "";
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ["table", "thead", "tbody", "tfoot", "tr", "td", "th", "caption", "p", "br", "strong", "em", "code", "pre", "sub", "sup"],
    ALLOWED_ATTR: ["colspan", "rowspan"],
    ALLOW_DATA_ATTR: false,
    ALLOW_ARIA_ATTR: false,
  });
}

export function documentPreview(text: string): string {
  const renderer = createDocumentMarkdown(text, (source, displayMode) => {
    try {
      return katex.renderToString(source, {
        output: "mathml", displayMode, trust: false, throwOnError: true, maxExpand: 150, maxSize: 12,
      });
    } catch {
      const raw = displayMode ? "$$" + source + "$$" : "$" + source + "$";
      return '<code class="equation-source">' + raw.replace(/[&<>]/g, (char) => "&#" + char.charCodeAt(0) + ";") + "</code>";
    }
  }).use({
    renderer: {
      html({ text }) { return /^<br\s*\/?>$/i.test(text) ? "<br>" : tablePreview(text); },
      image({ text }) { return "<span>" + text.replace(/[&<>"']/g, (value) => "&#" + value.charCodeAt(0) + ";") + "</span>"; },
      link({ tokens }) { return this.parser.parseInline(tokens); },
    },
  });
  return DOMPurify.sanitize(renderer.parse(text, { async: false }), {
    USE_PROFILES: { html: true, mathMl: true },
    ADD_TAGS: ["semantics", "annotation"],
    ADD_ATTR: ["encoding"],
    FORBID_TAGS: ["style", "iframe", "form", "input", "img"],
    FORBID_ATTR: ["style"],
  });
}

interface PreviewProps {
  text: string;
  limitMessage: string;
  resourceMessage: string;
  failureMessage: string;
}

export default function MarkdownPreview({ text, limitMessage, resourceMessage, failureMessage }: PreviewProps) {
  const result = useMemo(() => {
    if (text.length > 500_000) return { status: "large" } as const;
    try {
      return { status: "ok", html: documentPreview(text) } as const;
    } catch (error) {
      // A short but very wide grid can exceed the native scanner's limits.
      // Never feed rejected source to dangerouslySetInnerHTML or blank the editor.
      return { status: error instanceof RangeError ? "limit" : "failure" } as const;
    }
  }, [text]);
  if (result.status === "large") return <p className="preview-limit" role="status">{limitMessage}</p>;
  if (result.status !== "ok") return <>
    <p className="preview-limit" role="status">{result.status === "limit" ? resourceMessage : failureMessage}</p>
    <pre dir="auto" className="document-source">{text}</pre>
  </>;
  return <div className="markdown-preview" dangerouslySetInnerHTML={{ __html: result.html }} />;
}
