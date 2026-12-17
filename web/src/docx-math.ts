import { DOMParser } from "@xmldom/xmldom";
import * as docx from "docx";
import katex from "katex";

// Use the same public KaTeX serializer as preview. No second LaTeX grammar,
// internal KaTeX nodes or HTML rendering in the worker. Unsupported presentation
// nodes reject the entire expression instead of emitting partial math.
function elements(node: Element): Element[] {
  return Array.from(node.childNodes).filter((child): child is Element => child.nodeType === 1);
}

function unsupported(): never {
  throw new Error("Unsupported native equation");
}

function component(name: string, children: docx.MathComponent[]): docx.MathComponent {
  return new docx.BuilderElement({ name: "m:" + name, children });
}

function toWord(node: Element, depth: number): docx.MathComponent[] {
  if (!node || depth > 48) return unsupported();
  const children = elements(node);
  const convert = (element: Element) => toWord(element, depth + 1);
  const [base, second, third] = children;
  const kind = node.localName;
  switch (kind) {
    case "mstyle":
      if (node.hasAttribute("mathcolor") || node.hasAttribute("mathbackground")) return unsupported();
      return children.flatMap(convert);
    case "mrow":
    case "mtd":
      return children.flatMap(convert);
    case "mi":
    case "mo":
    case "mn":
    case "mtext": {
      const text = node.textContent ?? "";
      const variant = node.getAttribute("mathvariant");
      if (variant && variant !== "bold" && variant !== "normal" && variant !== "italic") return unsupported();
      if (kind === "mtext") return [new docx.MathRun({ text, normalText: true })];
      return [new docx.MathRun({
        text,
        style: variant === "normal" ? "plain" : variant === "bold" || variant === "italic" ? variant : undefined,
      })];
    }
    case "mfrac":
      if (node.hasAttribute("linethickness")) return unsupported();
      return [new docx.MathFraction({ numerator: convert(base), denominator: convert(second) })];
    case "msqrt":
      return [new docx.MathRadical({ children: children.flatMap(convert) })];
    case "mroot":
      return [new docx.MathRadical({ children: convert(base), degree: convert(second) })];
    case "msub":
    case "msup":
    case "msubsup":
    case "munder":
    case "mover":
    case "munderover": {
      if (kind === "mover" && node.getAttribute("accent") === "true") {
        const accent = second.textContent;
        if (!accent || accent.length !== 1) return unsupported();
        return [component("acc", [
          component("accPr", [docx.createMathAccentCharacter({ accent })]), component("e", convert(base)),
        ])];
      }
      const operator = base.localName === "mo" ? base.textContent : "";
      if (operator === "∑" || operator === "∫") {
        // Presentation MathML supplies limits but no reliable operand extent.
        // Keep following siblings in order rather than guessing that boundary.
        const Nary = operator === "∑" ? docx.MathSum : docx.MathIntegral;
        const above = kind === "msup" || kind === "mover";
        return [new Nary({
          children: [], limits: kind.startsWith("ms") ? "side" : "aboveBelow",
          subScript: above ? undefined : convert(second),
          superScript: above ? convert(second) : third ? convert(third) : undefined,
        })];
      }
      if (kind === "msub") return [new docx.MathSubScript({ children: convert(base), subScript: convert(second) })];
      if (kind === "msup") return [new docx.MathSuperScript({ children: convert(base), superScript: convert(second) })];
      if (kind === "msubsup") return [new docx.MathSubSuperScript({
        children: convert(base), subScript: convert(second), superScript: convert(third),
      })];
      if (kind === "munder" && !node.hasAttribute("accentunder")) {
        return [new docx.MathLimitLower({ children: convert(base), limit: convert(second) })];
      }
      return unsupported();
    }
    case "mtable": {
      const width = elements(base).length;
      if (!width || width > 64 || children.length > 256) return unsupported();
      return [component("m", children.map((row) => {
        const entries = elements(row);
        if (row.localName !== "mtr" || entries.length !== width) return unsupported();
        return component("mr", entries.map((entry) => component("e", convert(entry))));
      }))];
    }
    default:
      return unsupported();
  }
}

export function nativeEquation(source: string, displayMode: boolean): docx.Math | undefined {
  if (!source || source.length > 8192) return;
  try {
    const ml = katex.renderToString(source, {
      output: "mathml", displayMode, trust: false, throwOnError: true, maxExpand: 150, maxSize: 12,
    });
    const tree = new DOMParser({ errorHandler: unsupported }).parseFromString(ml, "application/xml");
    const root = tree.getElementsByTagName("semantics")[0];
    if (!root) return;
    const children = toWord(elements(root)[0], 0);
    if (children.length) return new docx.Math({ children });
  } catch {
    // The caller emits original delimiters plus a location-specific warning.
    return;
  }
}
