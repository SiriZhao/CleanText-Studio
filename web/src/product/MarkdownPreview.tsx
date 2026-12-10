import { useMemo } from "react";
import { Marked } from "marked";
import DOMPurify from "dompurify";
import katex from "katex";
import "katex/dist/katex.min.css";

const math = {
  block: /^(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\])(?:[ \t]*\n|$)/,
  inline: /^(?:\$(?![$\s])((?:\\.|[^$\n\\])+?)(?<!\s)\$|\\\(((?:\\.|[^\\\n])*)\\\))/,
};

const renderer = new Marked({ gfm: true, breaks: false }, {
  extensions: (["block", "inline"] as const).map((level) => ({
    name: "cleantext-math-" + level,
    level,
    start: (source: string) => {
      const dollar = source.indexOf(level === "block" ? "$$" : "$");
      const slash = source.indexOf(level === "block" ? "\\[" : "\\(");
      return dollar < 0 ? slash : slash < 0 ? dollar : Math.min(dollar, slash);
    },
    tokenizer(source: string) {
      const match = math[level].exec(source);
      if (!match) return;
      return { type: "cleantext-math-" + level, raw: match[0], text: (match[1] ?? match[2]).trim() };
    },
    renderer(token) {
      return katex.renderToString(token.text, {
        output: "mathml", displayMode: level === "block", trust: false, throwOnError: false, maxExpand: 150, maxSize: 12,
      });
    },
  })),
  renderer: {
    html() { return ""; },
    image({ text }) { return "<span>" + text.replace(/[&<>"']/g, (value) => "&#" + value.charCodeAt(0) + ";") + "</span>"; },
    link({ tokens }) { return this.parser.parseInline(tokens); },
  },
});

export function documentPreview(text: string): string {
  return DOMPurify.sanitize(renderer.parse(text, { async: false }), {
    USE_PROFILES: { html: true, mathMl: true },
    ADD_TAGS: ["semantics", "annotation"],
    ADD_ATTR: ["encoding"],
    FORBID_TAGS: ["style", "iframe", "form", "input", "img"],
    FORBID_ATTR: ["style"],
  });
}

export default function MarkdownPreview({ text, limitMessage }: { text: string; limitMessage: string }) {
  const html = useMemo(() => text.length <= 500_000 ? documentPreview(text) : undefined, [text]);
  if (html === undefined) return <p className="preview-limit" role="status">{limitMessage}</p>;
  return <div className="markdown-preview" dangerouslySetInnerHTML={{ __html: html }} />;
}
