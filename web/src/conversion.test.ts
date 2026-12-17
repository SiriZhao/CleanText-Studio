import { readFileSync } from "node:fs";
import { strFromU8, strToU8, unzipSync, zipSync } from "fflate";
import { cleanBrowserText } from "./browser-clean";
import { documentPreview } from "./product/MarkdownPreview";
import { describe, expect, it } from "vitest";
import { handleConversion, stripMarkdown, textToMarkdown } from "./conversion";
import { htmlToMarkdown, sanitizeDocumentHtml } from "./document-html";
import { validateDocxArchive } from "./zip-safety";

function readBlob(blob: Blob): Promise<ArrayBuffer> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.addEventListener("load", () => {
      if (reader.result instanceof ArrayBuffer) resolve(reader.result);
      else reject(new Error("Blob did not produce an ArrayBuffer."));
    });
    reader.addEventListener("error", () => reject(reader.error ?? new Error("Blob read failed.")));
    reader.readAsArrayBuffer(blob);
  });
}

describe("browser conversion", () => {
  it("keeps faithful text unchanged and recognizes only deterministic structure", () => {
    expect(textToMarkdown("1. First\r\nC:\\work\\app", "faithful"))
      .toBe("1. First\nC:\\work\\app");

    const smart = textToMarkdown(
      "1. Deployment\n\n- First item\n- Second item\n\nKeep this line.",
      "agent-ready",
    );
    expect(smart).toContain("# Deployment");
    expect(smart).toContain("- First item\n- Second item");
    expect(smart).toContain("Keep this line.");
    expect(smart).not.toContain("# Keep this line");
  });

  it("preserves literal paragraphs and numbering inside fences and indented code", () => {
    const source = "~~~powershell\n1. Not a heading\n    C:\\work\\app\n~~~\n    2. Also code";
    expect(textToMarkdown(source, "agent-ready")).toBe(source);
  });

  it("strips Markdown semantics while preserving links, images, lists, and tables as readable text", () => {
    const output = stripMarkdown(
      "# Title\n\n- item\n\n[Guide](https://example.test)\n\n![diagram](diagram.png)\n\n| A | B |\n| --- | --- |\n| one | two |",
    );
    expect(output).toContain("Title");
    expect(output).toContain("- item");
    expect(output).toContain("Guide (https://example.test)");
    expect(output).toContain("Image: diagram");
    expect(output).toContain("A\tB");
    expect(output).toContain("one\ttwo");
  });

  it("generates a structured DOCX and imports it through the local DOCX reader", async () => {
    const generated = await handleConversion({
      id: 1,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "# Runbook\n\n1. First\n2. Second\n\n```powershell\nGet-ChildItem C:\\work\\app\n```\n\n| Key | Value |\n| --- | --- |\n| A | B |\n",
    });

    expect(generated.ok).toBe(true);
    expect(generated.blob).toBeInstanceOf(Blob);
    const bytes = await readBlob(generated.blob!);
    expect(() => validateDocxArchive(bytes)).not.toThrow();

    const imported = await handleConversion({
      id: 2,
      action: "import",
      sourceFormat: "docx",
      targetFormat: "md",
      mode: "faithful",
      bytes,
    });
    expect(imported.error).toBeUndefined();
    expect(imported.ok).toBe(true);
    expect(imported.html).toContain("Runbook");
    expect(imported.html).toContain("Get-ChildItem C:\\work\\app");
    expect(imported.html).toContain("<table>");
    const markdown = htmlToMarkdown(imported.html!).markdown;
    expect(markdown).toMatch(/^# Runbook\n/);
    expect(markdown).toContain("```powershell\nGet-ChildItem C:\\work\\app\n```");
    expect(markdown).toContain("| Key | Value |\n| --- | --- |\n| A | B |");
    expect(markdown.indexOf("Runbook")).toBeLessThan(markdown.indexOf("First"));
    expect(imported.warnings).toEqual(expect.arrayContaining([
      expect.stringContaining("OMML equations"),
    ]));
  });

  it("keeps merged table markup and strips active and externally loaded elements", () => {
    const source = '<h1>Title</h1><img alt="Diagram" src="https://example.test/a.png" ' +
      'srcset="https://example.test/b.png 2x" style="background:url(https://example.test/c.png)">' +
      '<table><tr><td colspan="2">Merged content</td></tr></table>' +
      '<iframe src="https://example.test/frame"></iframe><a href="javascript:void(0)">Link</a>';
    const safe = sanitizeDocumentHtml(source);
    expect(safe).not.toMatch(/example\.test|javascript:|<iframe|srcset|style=/);
    const { markdown, warnings } = htmlToMarkdown(source);
    expect(markdown).toMatch(/Image: Diagram/);
    expect(markdown).toContain('<td colspan="2">Merged content</td>');
    expect(warnings).toHaveLength(2);
    const rendered = documentPreview(markdown.replace("<table>", '<table onclick="run()"><img src="https://example.test">'));
    expect(rendered).toContain('<td colspan="2">Merged content</td>');
    expect(rendered).not.toMatch(/onclick|<img|example\.test/);
  });

  it("returns local diagnostics for DOC input, malformed DOCX, and unsupported equations", async () => {
    const legacy = await handleConversion({
      id: 3,
      action: "convert",
      sourceFormat: "doc",
      targetFormat: "md",
      mode: "faithful",
    });
    expect(legacy.ok).toBe(false);
    expect(legacy.error).toContain("desktop app");

    const malformed = await handleConversion({
      id: 4,
      action: "import",
      sourceFormat: "docx",
      targetFormat: "md",
      mode: "faithful",
      bytes: new TextEncoder().encode("not a DOCX archive").buffer,
    });
    expect(malformed.ok).toBe(false);
    expect(malformed.error).toContain("DOCX archive");

    const formula = await handleConversion({
      id: 5,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "Energy $\\unknownmacro{x}$",
    });
    expect(formula.ok).toBe(true);
    const xml = documentXml(await readBlob(formula.blob!));
    expect(xml.getElementsByTagName("m:oMath")).toHaveLength(0);
    expect(xml.documentElement.textContent).toContain("$\\unknownmacro{x}$");
    expect(formula.warnings.join(" ")).toContain("native OMML");
  });
});

describe("DOCX archive validation", () => {
  it("rejects inconsistent local names, altered lengths and XML declarations before import", async () => {
    const zip = zipSync({ "word/document.xml": strToU8('<!DOCTYPE document><document/>') });
    const modified = zip.slice();
    modified[30] = "!".charCodeAt(0);
    expect(() => validateDocxArchive(modified.buffer)).toThrow("header conflicts");
    const wrongLength = zip.slice();
    wrongLength[22] ^= 1;
    expect(() => validateDocxArchive(wrongLength.buffer)).toThrow("checksum conflicts");
    const imported = await handleConversion({
      id: 1, action: "import", sourceFormat: "docx", targetFormat: "md", mode: "faithful", bytes: zip.buffer as ArrayBuffer,
    });
    expect(imported.ok).toBe(false);
    expect(imported.error).toContain("XML declarations");
  });

  it("rejects path traversal and unbounded files before parser import", async () => {
    const valid = await handleConversion({
      id: 7,
      action: "convert",
      sourceFormat: "md",
      targetFormat: "docx",
      mode: "faithful",
      text: "content",
    });
    const buffer = await readBlob(valid.blob!);
    const bytes = new Uint8Array(buffer.slice(0));
    const name = new TextEncoder().encode("word/document.xml");
    let replaced = 0;
    for (let offset = 0; offset <= bytes.length - name.length; offset += 1) {
      if (name.every((value, index) => bytes[offset + index] === value)) {
        const traversal = new TextEncoder().encode(`../${"x".repeat(name.length - 3)}`);
        bytes.set(traversal, offset);
        replaced += 1;
        offset += name.length - 1;
      }
    }
    expect(replaced).toBeGreaterThanOrEqual(2);
    expect(() => validateDocxArchive(bytes.buffer)).toThrow("unsafe path");
    expect(() => validateDocxArchive(new ArrayBuffer(64 * 1024 * 1024 + 1))).toThrow(
      "ZIP directory is missing",
    );
  });
});

function documentXml(buffer: ArrayBuffer): Document {
  const zip = unzipSync(new Uint8Array(buffer));
  const xml = new DOMParser().parseFromString(strFromU8(zip["word/document.xml"]), "application/xml");
  expect(xml.getElementsByTagName("parsererror")).toHaveLength(0);
  return xml;
}

const keepStructure = { removeMarkdown: false, removeEmoji: true, cleanInstructionalLabels: true, preserveMath: true };

async function exportWord(source: string) {
  const generated = await handleConversion({
    id: 8, action: "convert", sourceFormat: "md", targetFormat: "docx", mode: "smart", text: source,
  });
  expect(generated.error).toBeUndefined();
  const bytes = await readBlob(generated.blob!);
  return { bytes, xml: documentXml(bytes), warnings: generated.warnings };
}

describe("shared table and formula boundaries", () => {
  it("retains empty boundary cells and never promotes literal code to math during default cleanup", async () => {
    const defaults = { ...keepStructure, removeMarkdown: true };
    for (const input of ["A\tB\t\nX\tY\t", "\tB\tC\n\tY\tZ", "|A|B|\n|--|--|\n|1||\n|2| |"]) {
      const expected = input.startsWith("|") ? "A\tB\n1\t\n2\t" : input;
      const output = cleanBrowserText(input, defaults);
      expect(output).toBe(expected);
      expect(stripMarkdown(input)).toBe(expected);
      expect(cleanBrowserText(output, defaults)).toBe(expected);
      const { xml } = await exportWord(output);
      expect(xml.getElementsByTagName("w:tc")).toHaveLength(6);
    }
    const sample = readFileSync("../evaluation/showcase/field-notes.md", "utf8");
    const cleaned = cleanBrowserText(sample, defaults);
    expect(cleaned).toContain("\x60\x60\x60python");
    expect(documentPreview(cleaned).match(/<math\b/g)).toHaveLength(3);
    const { xml } = await exportWord(cleaned);
    expect(xml.getElementsByTagName("w:tc")).toHaveLength(9);
    expect(xml.getElementsByTagName("m:oMath")).toHaveLength(3);
    expect(xml.documentElement.textContent).toContain("$not_math$");
  });

  it("escapes literal TSV pipes without turning absolute values into norms", () => {
    const tabular = "A\tB\n1\t$|x|$\n2\t\x60a|b\x60\n3\ta|b";
    const output = cleanBrowserText(tabular, keepStructure);
    expect(output).toContain("| 1 | $|x|$ |");
    expect(output).toContain("| 2 | \x60a|b\x60 |");
    expect(output).toContain("| 3 | a\\|b |");
    expect(cleanBrowserText(output, keepStructure)).toBe(output);
  });

  it("uses the same recovery for TSV and fixed-width columns, without splitting prose", () => {
    for (const separator of ["\t", "    "]) {
      const data = [["城市", "Value"], ["東京", "12"], ["القاهرة", "14"]].map((row) => row.join(separator)).join("\n");
      const output = cleanBrowserText(data, keepStructure);
      expect(output).toContain("| 東京 | 12 |");
      expect(documentPreview(data).match(/<tr>/g)).toHaveLength(3);
    }
    expect(documentPreview("A | B\nC | D\nE | F")).not.toContain("<table>");
    const table = "| A | B |\n|---|---|\n| $x_i$ | \x60$code$\x60 |";
    expect(cleanBrowserText(table, { ...keepStructure, preserveMath: false })).toContain("| x_i | \x60$code$\x60 |");
  });

  it("recovers the demonstration file and retains native editable equations in the right cells", async () => {
    const source = readFileSync("../evaluation/showcase/field-notes.md", "utf8");
    const cleaned = cleanBrowserText(source, keepStructure);
    expect(cleaned).toContain("| --- | --- | --- |");
    expect(cleaned).not.toContain("🚀");
    expect(cleaned).toContain('flags = "A|B"  # $not_math$');
    expect(cleanBrowserText(cleaned, keepStructure)).toBe(cleaned);
    for (const sample of [source, cleaned]) {
      const preview = documentPreview(sample);
      expect(preview.match(/<tr>/g)).toHaveLength(3);
      expect(preview.match(/<math\b/g)).toHaveLength(3);
      expect(preview).toContain("<code>a|b</code>");
      expect(stripMarkdown(sample)).toContain("A-01\t$\\frac{1}{\\sqrt{x_i}}$\ta|b");
      const { xml, warnings, bytes } = await exportWord(sample);
      expect(warnings).toEqual([]);
      expect(xml.getElementsByTagName("w:tbl")).toHaveLength(1);
      expect(xml.getElementsByTagName("w:tr")).toHaveLength(3);
      expect(xml.getElementsByTagName("m:oMath")).toHaveLength(3);
      const cells = xml.getElementsByTagName("w:tc");
      expect(cells).toHaveLength(9);
      expect(cells[4].getElementsByTagName("m:f")[0].getElementsByTagName("m:rad")[0]
        .getElementsByTagName("m:sSub")[0].textContent).toBe("xi");
      expect(cells[5].textContent).toBe("a|b");
      expect(cells[7].getElementsByTagName("m:sSubSup")[0].textContent).toBe("y23");
      expect(xml.getElementsByTagName("m:nary")).toHaveLength(1);
      expect(xml.getElementsByTagName("w:hyperlink")[0].textContent).toBe("protocol");
      expect(xml.documentElement.textContent).toContain("$not_math$");
      const imported = await handleConversion({
        id: 9, action: "import", sourceFormat: "docx", targetFormat: "md", mode: "faithful", bytes,
      });
      expect(imported.error).toBeUndefined();
      const markdown = htmlToMarkdown(imported.html!).markdown;
      expect(markdown).toContain("$\\frac{1}{\\sqrt{x_{i}}}$");
      expect(markdown).toContain("\x60a|b\x60");
      expect(markdown).toContain("\\sum_{i=1}^{n} x_{i}");
      const again = await exportWord(markdown.replace("A-01", "A-03"));
      expect(again.xml.getElementsByTagName("w:tc")[3].textContent).toBe("A-03");
      expect(again.xml.getElementsByTagName("m:oMath")).toHaveLength(3);
    }
  });

  it("keeps malformed rows and unsupported equation source with locations", async () => {
    const source = "| A | B |\n|---|---|\n| 1 | 2 | extra |\n\n| C | D |\n|---|---|\n| α | $\\oops{x}$ |";
    const { xml, warnings } = await exportWord(source);
    expect(xml.documentElement.textContent).toContain("extra");
    expect(xml.documentElement.textContent).toContain("$\\oops{x}$");
    expect(warnings.join("\n")).toContain("Inconsistent table width");
    expect(warnings.join("\n")).toContain("R2C2");
    expect(documentPreview(source)).toContain("extra");
  });

  it("renders scripts, roots, integrals, limits, matrices and accents with editable OMML", async () => {
    const source = [
      "Energy $E=mc^2$", "**\\(x_{ij}\\)**", "\\[\\int_0^1 x^2\\,dx\\]",
      "$\\sqrt[3]{x}$", "$\\bar{x}$", "$$\\lim_{x\\to0}\\frac{\\sin x}{x}$$",
      "$$\\begin{bmatrix}a&b\\\\c&d\\end{bmatrix}$$",
    ].join("\n\n");
    const { xml, warnings } = await exportWord(source);
    expect(warnings).toEqual([]);
    expect(xml.getElementsByTagName("m:oMath")).toHaveLength(7);
    for (const tag of ["sSup", "sSub", "nary", "rad", "f", "limLow", "acc", "m"]) {
      expect(xml.getElementsByTagName("m:" + tag).length, tag).toBeGreaterThan(0);
    }
    expect(xml.getElementsByTagName("m:mr")).toHaveLength(2);
  });

  it("preserves code, escaped currency, user tokens and non-emoji joiners", () => {
    const literal = "CLEANTEXTMATHTOKEN0END 👩🏾‍💻 क्‍ष\n\n\x60$var$ 😀\x60\n\n~~~python\n# 🚀 $var$\n~~~\n\n\\$90 and $12.50 plus $20.00";
    for (const preserveMath of [false, true]) {
      const output = cleanBrowserText(literal, { ...keepStructure, preserveMath });
      expect(output).toBe(literal.replace("👩🏾‍💻", ""));
      expect(documentPreview(output)).not.toContain("<math");
    }
  });
});
