import { documentWarning } from "./document-warnings";
import { DOMParser, XMLSerializer } from "@xmldom/xmldom";
import { strToU8, unzipSync, zipSync } from "fflate";

const MATH = "http://schemas.openxmlformats.org/officeDocument/2006/math";
const WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main";
const BODY = "word/document.xml";
const serializer = new XMLSerializer();

function mathChildren(element: Element): Element[] {
  return Array.from(element.childNodes).filter((child): child is Element =>
    child.nodeType === 1 && (child as Element).namespaceURI === MATH);
}

function value(node?: Element, fallback = ""): string {
  return node?.getAttributeNS(MATH, "val") ?? fallback;
}

function unsupported(): never {
  throw new Error("Unsupported OMML structure");
}

function tex(node: Element, depth = 0): string {
  if (!node || depth > 48) return unsupported();
  const children = mathChildren(node);
  const child = (name: string) => children.find((item) => item.localName === name);
  const part = (name: string) => tex(child(name) ?? unsupported(), depth + 1);
  const script = (name: "sub" | "sup") => {
    const content = child(name) ? part(name) : "";
    return content ? (name === "sub" ? "_" : "^") + "{" + content + "}" : "";
  };
  const join = (items: Element[], delimiter = "") => items.map((item) => tex(item, depth + 1)).join(delimiter);
  switch (node.localName) {
    case "oMath":
    case "e":
    case "num":
    case "den":
    case "deg":
    case "sub":
    case "sup":
    case "lim":
    case "fName":
      return join(children.filter((item) => item.localName !== "argPr"));
    case "r": {
      const runs = children.filter((item) => item.localName === "t");
      if (!runs.length) return unsupported();
      const raw = runs.map((item) => item.textContent ?? "").join("");
      if (/[\\\r\n]/.test(raw)) return unsupported();
      const text = raw.replace(/([{}$&#_%])/g, "\\$1");
      const properties = child("rPr");
      if (properties?.getElementsByTagNameNS(MATH, "nor").length) return "\\text{" + text + "}";
      if (value(properties?.getElementsByTagNameNS(MATH, "sty")[0]) === "b") return "\\mathbf{" + text + "}";
      return text.replace(/⁡/g, "").replace(/−/g, "-");
    }
    case "f": {
      const type = value(child("fPr")?.getElementsByTagNameNS(MATH, "type")[0]);
      if (type && type !== "bar") return unsupported();
      return "\\frac{" + part("num") + "}{" + part("den") + "}";
    }
    case "rad": {
      const degree = child("deg") ? part("deg") : "";
      return "\\sqrt" + (degree ? "[" + degree + "]" : "") + "{" + part("e") + "}";
    }
    case "sSub":
    case "sSup":
    case "sSubSup": {
      const base = part("e");
      return (Array.from(base).length > 1 ? "{" + base + "}" : base) + script("sub") + script("sup");
    }
    case "nary": {
      const symbol = value(child("naryPr")?.getElementsByTagNameNS(MATH, "chr")[0], "∫");
      const command = symbol === "∑" ? "\\sum" : symbol === "∫" ? "\\int" : unsupported();
      return command + script("sub") + script("sup") + " " + part("e");
    }
    case "limLow":
    case "limUpp": {
      const body = part("e");
      const sign = node.localName === "limLow" ? "_" : "^";
      return (body === "lim" ? "\\lim" : "{" + body + "}") + sign + "{" + part("lim") + "}";
    }
    case "func": return part("fName") + " " + part("e");
    case "acc": {
      const accent = value(child("accPr")?.getElementsByTagNameNS(MATH, "chr")[0]);
      const command = new Map([["ˉ", "bar"], ["̅", "bar"], ["→", "vec"], ["⃗", "vec"], ["^", "hat"], ["ˆ", "hat"]]).get(accent);
      return "\\" + (command ?? unsupported()) + "{" + part("e") + "}";
    }
    case "m": return "\\begin{matrix}" + join(children.filter((item) => item.localName === "mr"), "\\\\") + "\\end{matrix}";
    case "mr": return join(children, "&");
    case "d": {
      const props = child("dPr");
      const open = value(props?.getElementsByTagNameNS(MATH, "begChr")[0], "(");
      const close = value(props?.getElementsByTagNameNS(MATH, "endChr")[0], ")");
      if (!["(", "[", "|", "{"].includes(open) || ![")", "]", "|", "}"].includes(close)
        || children.filter((entry) => entry.localName === "e").length !== 1) return unsupported();
      return (open === "{" ? "\\{" : open) + part("e") + (close === "}" ? "\\}" : close);
    }
    default:
      return unsupported();
  }
}

function equationRun(document: Document, equation: Element, warnings: string[], index: number): Element {
  const run = document.createElementNS(WORD, "w:r");
  const properties = document.createElementNS(WORD, "w:rPr");
  const style = document.createElementNS(WORD, "w:rStyle");
  const text = document.createElementNS(WORD, "w:t");
  try {
    const result = tex(equation).trim();
    if (!result) return unsupported();
    const parent = equation.parentNode as Element;
    const block = parent.localName === "oMathPara" || (
      parent.localName === "p" && parent.getElementsByTagNameNS(WORD, "jc")[0]?.getAttributeNS(WORD, "val") === "center"
      && parent.getElementsByTagNameNS(WORD, "r").length === 0
    );
    const delimiter = block ? "$$" : "$";
    text.textContent = delimiter + result + delimiter;
    style.setAttributeNS(WORD, "w:val", "CleanTextEquation");
  } catch {
    // Do not guess an unknown operator. Keep its original XML inert and visible.
    warnings.push(documentWarning("omml", "OMML #" + index));
    text.textContent = serializer.serializeToString(equation);
    style.setAttributeNS(WORD, "w:val", "CleanTextInlineCode");
  }
  properties.appendChild(style);
  run.appendChild(properties);
  run.appendChild(text);
  return run;
}

/** Mammoth ignores m:oMath. Turn each equation into one styled run in place
 * before reading the rest of the document through its ordinary style map.
 * Only called in a Worker and after validateDocxArchive. */
export function prepareWordEquations(bytes: ArrayBuffer, warnings: string[]): ArrayBuffer {
  const data = new Uint8Array(bytes);
  const body = unzipSync(data, { filter: (entry) => entry.name === BODY })[BODY];
  if (!body) throw new Error("Missing Word document body.");
  const xml = new TextDecoder("utf-8", { fatal: true }).decode(body);
  if (/<!DOCTYPE|<!ENTITY/i.test(xml)) throw new Error("Unsupported XML declarations.");
  if (!/<(?:[\w.-]+:)?oMath\b/.test(xml)) return bytes;
  if (body.byteLength > 16 * 1024 * 1024) throw new Error("resource_limit");
  const document = new DOMParser({ errorHandler: () => { throw new Error("Invalid Word XML."); } })
    .parseFromString(xml, "application/xml");
  const equations = Array.from(document.getElementsByTagNameNS(MATH, "oMath"));
  if (equations.length > 10000) throw new Error("resource_limit");
  for (const [index, equation] of equations.entries()) {
    const parent = equation.parentNode!;
    parent.replaceChild(equationRun(document, equation, warnings, index + 1), equation);
  }
  for (const paragraph of Array.from(document.getElementsByTagNameNS(MATH, "oMathPara"))) {
    const parent = paragraph.parentNode!;
    for (const child of Array.from(paragraph.childNodes)) {
      if ((child as Element).namespaceURI === WORD) parent.insertBefore(child, paragraph);
    }
    parent.removeChild(paragraph);
  }
  const files = unzipSync(data, { filter: (entry) => entry.name !== BODY });
  files[BODY] = strToU8(serializer.serializeToString(document));
  return zipSync(files, { level: 0 }).buffer as ArrayBuffer;
}
