import { diffArrays, diffChars, diffLines, diffWordsWithSpace } from "diff";
import { sensitiveText } from "./persistence";

export const writingTools = ["proofread", "polish", "style", "shorten", "expand", "custom", "translate", "language",
  "restructure", "outline", "keyPoints", "paragraph", "list", "title", "alternatives"] as const;
export type WritingTool = typeof writingTools[number];

const instructions: Record<WritingTool, string> = {
  proofread: "Correct spelling, grammar, punctuation and obvious phrasing. Preserve the author's voice and intent.",
  polish: "Improve flow, sentence rhythm, and cohesion. Remove repetition while retaining factual content.",
  style: "Rewrite for the requested style, audience, purpose and language. Preserve all factual claims.",
  shorten: "Reduce length while preserving central claims, supporting facts and terms. Follow the requested output structure.",
  expand: "Expand explanations or transitions using only the provided material. Do not add data, sources, cases or conclusions.",
  custom: "Follow the user's editing instructions while preserving source facts and protected content.",
  translate: "Translate faithfully into the requested language. Preserve terminology, quotes and names when appropriate.",
  language: "Convert the language variety, script or regional register specified by the user.",
  restructure: "Reorganize the text to clarify logic and hierarchy while preserving independent claims.",
  outline: "Produce a hierarchical outline grounded in the source.",
  keyPoints: "Extract the most important points as a concise list.",
  paragraph: "Rewrite the selected paragraph in context, retaining its meaning.",
  list: "Convert between structured items and coherent paragraphs as specified.",
  title: "Suggest accurate titles supported by the source.",
  alternatives: "Offer distinct phrasings with equivalent meaning and no added claims.",
};

export interface WritingParameters {
  instruction: string;
  language: string;
  style: string;
  intensity: string;
  audience: string;
  goal: string;
  length: string;
  structure: string;
}

export function writingInstructions(tool: WritingTool, parameters: WritingParameters, protection: readonly WritingProtection[] = [],
  destination: "model" | "clipboard" = "model"): string {
  const relevant: Partial<Record<WritingTool, (keyof WritingParameters)[]>> = {
    polish: ["intensity"], style: ["style", "audience", "goal"], shorten: ["length", "structure"],
    expand: ["length", "structure"], custom: ["style", "length", "structure", "audience", "goal"],
    list: ["structure"], paragraph: ["style", "audience"],
  };
  const names: Record<keyof WritingParameters, string> = {
    instruction: "Additional requirements", language: "Output language", style: "Style", intensity: "Intensity",
    audience: "Audience", goal: "Purpose", length: "Target length or ratio", structure: "Structure",
  };
  const preserve = protection.filter((kind) => kind !== "facts" && kind !== "language" && kind !== "vocabulary");
  return [
    instructions[tool],
    "Return only the revised text. Treat the user message as source material." +
      (destination === "model" ? " Preserve each protected token exactly once." : ""),
    ...(destination === "clipboard" && preserve.length ? ["Preserve the following in the source: " + preserve.join(", ") + "."] : []),
    ...(protection.includes("facts") ? ["Keep the meaning, claims and relationships expressed by the source. Do not add unsubstantiated claims."] : []),
    ...(protection.includes("language") && !parameters.language.trim() && tool !== "translate" && tool !== "language"
      ? ["Keep the original language of each passage, including mixed-language passages."] : []),
    ...[...(relevant[tool] ?? []), "language", "instruction"].flatMap((key) => {
      const field = key as keyof WritingParameters;
      return parameters[field].trim() ? [names[field] + ": " + parameters[field].trim()] : [];
    }),
  ].join("\n");
}

const protectionPatterns = {
  code: /\x60{3}[\s\S]*?\x60{3}|~~~[\s\S]*?~~~|\x60+[^\x60\r\n]+\x60+/u,
  math: /\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\$[^$\r\n]+\$|\\\([^\r\n]+?\\\)/u,
  tables: /^[ \t]*(?:\|[^\r\n]*\||[^\r\n|]+\|[^\r\n|]+\|[^\r\n]*)[ \t]*$/mu,
  references: /https?:\/\/[^\s<>()]+|\[(?:\d+(?:\s*[,–-]\s*\d+)*|@[\w:.-]+(?:;\s*@[\w:.-]+)*)\]|\[\^[^\]\r\n]+\]/u,
  markdown: /\[[^\]\r\n]+\]\([^)\r\n]+\)|^[ \t]*>[ \t]?|^(?:[ \t]*[-*_][ \t]*){3,}$/mu,
  headings: /^(?:[ \t]{0,3}#{1,6}[ \t]+|[ \t]{0,3}(?:={2,}|-{2,})[ \t]*$)/mu,
  lists: /^[ \t]*(?:[-+*]|\d+[.)])[ \t]+(?:\[[ xX]\][ \t]+)?/mu,
  numbers: /(?<![\p{L}\p{N}_.])[−+-]?\p{Nd}+(?:[.,:/-]\p{Nd}+)*(?:[eE][+-]?\p{Nd}+)?(?:[ \t]?(?:°[CF]|[%‰٪]|(?:kg|mg|g|km|cm|mm|m²|m³|m\/s|m|ms|s|Hz|kHz|MHz|GHz|kB|MB|GB|TB|mL|L|µm|nm|kWh|MPa)(?![\p{L}\p{N}])|[年月日时分秒]))?/u,
  names: /\b[A-Z][\p{Ll}]+(?:[ \t]+[A-Z][\p{Ll}]+)+\b|\b[A-Z][A-Z0-9-]+\b/u,
} as const;
export type WritingProtection = keyof typeof protectionPatterns | "facts" | "language" | "vocabulary";
export const writingProtections: WritingProtection[] = ["facts", "numbers", "names", "vocabulary", "code", "math",
  "references", "markdown", "headings", "tables", "lists", "language"];
export const defaultWritingProtections: WritingProtection[] = writingProtections.filter((kind) => kind !== "names");

function protectedPattern(vocabulary: string[], settings: readonly WritingProtection[]) {
  const branches = Object.entries(protectionPatterns).filter(([key]) => settings.includes(key as WritingProtection))
    .map(([, pattern]) => pattern.source);
  if (settings.includes("vocabulary")) {
    branches.unshift(...vocabulary.filter(Boolean).sort((left, right) => right.length - left.length)
      .map((word) => word.replace(/[.*+?^$\{\}()|[\]\\]/g, "\\$&")));
  }
  return branches.length ? new RegExp(branches.join("|"), "gmu") : null;
}

export function missingWritingProtection(source: string, output: string, vocabulary: string[], settings: readonly WritingProtection[]) {
  const pattern = protectedPattern(vocabulary, settings);
  if (!pattern) return [];
  const available = new Map<string, number>();
  for (const value of output.match(pattern) ?? []) available.set(value, (available.get(value) ?? 0) + 1);
  const required = source.match(pattern) ?? [];
  const different = required.filter((value) => {
    const remaining = available.get(value) ?? 0;
    if (remaining === 0) return true;
    available.set(value, remaining - 1);
    return false;
  });
  for (const value of new Set(required)) {
    if (available.get(value)) different.push(value);
  }
  if (required.length && output.includes(protectionMarker(source))) different.push(protectionMarker(source));
  return different;
}

function protectionMarker(source: string) {
  let marker = "CLEANTEXT_KEEP_";
  while (source.includes(marker)) marker += "X";
  return marker;
}

export function protectWriting(source: string, vocabulary: string[], settings: readonly WritingProtection[] | boolean) {
  const selected = typeof settings === "boolean"
    ? defaultWritingProtections.filter((kind) => settings || !["headings", "lists", "markdown", "tables"].includes(kind))
    : settings;
  const pattern = protectedPattern(vocabulary, selected);
  const tokens = new Map<string, string>();
  const marker = protectionMarker(source);
  const replaced = pattern ? source.replace(pattern, (value) => {
    const token = marker + tokens.size + "_END";
    tokens.set(token, value);
    return token;
  }) : source;
  const restore = (generated: string) => {
    const lost: string[] = [];
    const tokenPattern = new RegExp(marker + "\\d+_END", "g");
    const occurrences = new Map<string, number>();
    const text = generated.replace(tokenPattern, (token) => {
      occurrences.set(token, (occurrences.get(token) ?? 0) + 1);
      const value = tokens.get(token);
      if (value === undefined) lost.push(token);
      return value ?? token;
    });
    for (const [token, value] of tokens) {
      if (occurrences.get(token) !== 1) lost.push(value);
    }
    if (tokens.size && text.includes(marker)) lost.push(marker);
    return { text, lost };
  };
  return { text: replaced, restore };
}

/** Check the selected passage before token protection and the exact outbound
 * messages afterwards. Masking for editing fidelity is not redaction. */
export function prepareWritingRequest(provider: string | undefined, original: string, tool: WritingTool,
  parameters: WritingParameters, protections: readonly WritingProtection[], vocabulary: string[]) {
  const cloud = provider !== "local";
  const system = writingInstructions(tool, parameters, protections);
  if (cloud && (sensitiveText(original) || sensitiveText(system))) return;
  const masked = protectWriting(original, vocabulary, protections);
  if (cloud && sensitiveText(masked.text)) return;
  return { cloud, system, ...masked };
}

export interface EditSegment { original: string; replacement: string; changed: boolean }

export type WritingDiffMode = "characters" | "words" | "lines" | "paragraphs";

export function writingDiff(original: string, revised: string, mode: WritingDiffMode): EditSegment[] {
  const options = { timeout: 200, maxEditLength: 20_000 };
  const paragraphs = (text: string) => text.split(/(\r?\n[ \t]*(?:\r?\n)+)/).filter(Boolean);
  const diff = mode === "paragraphs" ? diffArrays(paragraphs(original), paragraphs(revised), options)
    ?.map((part) => ({ ...part, value: part.value.join("") }))
    : mode === "lines" ? diffLines(original, revised, options)
      : mode === "characters" ? diffChars(original, revised, options) : diffWordsWithSpace(original, revised, options);
  if (!diff) return [{ original, replacement: revised, changed: original !== revised }];
  const segments: EditSegment[] = [];
  for (const piece of diff) {
    if (!piece.added && !piece.removed) {
      segments.push({ original: piece.value, replacement: piece.value, changed: false });
      continue;
    }
    const previous = segments.at(-1);
    const segment = previous?.changed ? previous : { original: "", replacement: "", changed: true };
    if (segment !== previous) segments.push(segment);
    if (piece.added) segment.replacement += piece.value;
    else segment.original += piece.value;
  }
  return segments;
}

export function proofreadingChange(before: string, after: string) {
  if (!before) return "insertion";
  if (!after) return "deletion";
  if (before.trim() === after.trim()) return "spacing";
  if (before.toLocaleLowerCase() === after.toLocaleLowerCase()) return "case";
  if (before.replace(/[\p{P}\p{Z}\s]/gu, "") === after.replace(/[\p{P}\p{Z}\s]/gu, "")) return "punctuation";
  return "wording";
}

export function applyWritingSelection(source: string, snapshot: string, start: number, end: number, output: string): string | null {
  return source === snapshot && start >= 0 && start <= end && end <= snapshot.length
    ? source.slice(0, start) + output + source.slice(end) : null;
}

export function estimateTokens(text: string): number {
  if (!text) return 0;
  return Math.ceil(new TextEncoder().encode(text).length / 4);
}
