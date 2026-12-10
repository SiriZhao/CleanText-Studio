import { lexer } from "marked";
import { parseDocument, stringify } from "yaml";
import { estimateTokens } from "./writing-tools";
import { sensitiveText } from "./persistence";
import { projectFieldValues } from "./project-context";

export const sectionKinds = [
  "Role", "Objective", "Background", "Context", "Project", "Environment", "Requirements", "Scope",
  "Workflow", "Tools", "Permissions", "Constraints", "Prohibitions", "Testing", "Acceptance Criteria",
  "Deliverables", "Output Format", "Examples", "References", "Custom Section",
] as const;
export const assetKinds = ["prompt", "template", "project", "profile", "policy", "test", "workflow"] as const;
export type AssetKind = typeof assetKinds[number];
export const variableTypes = ["text", "multiline", "number", "boolean", "choice", "choices", "path", "date", "list", "code", "markdown", "project", "custom"] as const;

export interface Section {
  id: string;
  title: string;
  body: string;
  active: boolean;
  literal?: boolean;
  required?: boolean;
  kind?: typeof sectionKinds[number];
}
export interface Variable {
  name: string;
  label: string;
  type: typeof variableTypes[number];
  required: boolean;
  initial: string;
  choices: string;
  help: string;
  example?: string;
  pattern?: string;
}
export interface Attachment {
  id: string;
  name: string;
  original: string;
  start: number;
  end: number;
  include: boolean;
  tags?: string;
  previous?: string;
  ranges?: AttachmentRange[];
  budget?: number;
  summary?: { text: string; model: string; start: number; end: number; ranges?: string };
  useSummary?: boolean;
}
export interface AttachmentRange { start: number; end: number }
export interface Revision {
  id: string;
  parent?: string;
  date: string;
  note: string;
  snapshot: Snapshot;
}
export interface GraphNode {
  id: string;
  name: string;
  role: string;
  platform: string;
  task: string;
  context: string;
  scope: string;
  tools: string;
  forbidden: string;
  path: string;
  input: string;
  output: string;
  acceptance: string;
  checks?: string;
  handoff?: string;
  template?: string;
  dependsOn: string[];
  x: number;
  y: number;
}
export interface Snapshot {
  title: string;
  body: string;
  sections: Section[];
  variables: Variable[];
  values: Record<string, string>;
  attachments: Attachment[];
  project: string;
  profile: string;
  policy: string;
  template?: string;
  target: string;
  task: string;
  contextMode: "none" | "brief" | "full" | "selected";
  contextFields: string[];
  contextAttachments?: string[];
  contextLimit?: number;
  budget: number;
  nodes: GraphNode[];
  testInput: string;
  assertions: string;
}
export interface StudioAsset extends Snapshot {
  id: string;
  kind: AssetKind;
  tags: string[];
  folder: string;
  created: string;
  updated: string;
  favorite: boolean;
  revisions: Revision[];
}
export interface StudioStore { schemaVersion: 1; assets: StudioAsset[]; globals: Record<string, string> }
export const emptyStore: StudioStore = { schemaVersion: 1, assets: [], globals: {} };

const uid = () => crypto.randomUUID();
const stamp = () => new Date().toISOString();
const snapshotDefaults: Snapshot = {
  title: "", body: "", sections: [], variables: [], values: {}, attachments: [], project: "", profile: "",
  policy: "", template: "", target: "generic-coding", task: "", contextMode: "none", contextFields: [],
  contextAttachments: undefined, contextLimit: undefined, budget: 8192, nodes: [],
  testInput: "", assertions: "",
};

export function newAsset(kind: AssetKind, title: string, extra: Partial<Snapshot> = {}): StudioAsset {
  const time = stamp();
  return { ...snapshotDefaults, ...extra, id: uid(), kind, title, tags: [], folder: "", created: time, updated: time, favorite: false, revisions: [] };
}

export function snapshot(asset: StudioAsset): Snapshot {
  return Object.fromEntries(Object.keys(snapshotDefaults).map((key) => [key, asset[key as keyof Snapshot]])) as unknown as Snapshot;
}

export function recordRevision(asset: StudioAsset, note: string, next?: Partial<Snapshot>): StudioAsset {
  const result = { ...asset, ...next };
  const revision: Revision = { id: uid(), parent: asset.revisions[0]?.id, date: stamp(), note, snapshot: snapshot(result) };
  return { ...result, updated: revision.date, revisions: [revision, ...asset.revisions] };
}

export function restoreRevision(asset: StudioAsset, revision: Revision): StudioAsset {
  return recordRevision(asset, "restore: " + revision.id, { ...snapshotDefaults, ...revision.snapshot });
}

export function sourceText(asset: Snapshot): string {
  return [asset.body, ...asset.sections.filter((section) => section.active).map((section) =>
    section.literal ? section.body : "## " + section.title + "\n\n" + section.body)].filter(Boolean).join("\n\n");
}

export function normalizeAttachmentRanges(ranges: AttachmentRange[]): AttachmentRange[] {
  const sorted = ranges.filter(({ start, end }) => end > start).slice().sort((a, b) => a.start - b.start);
  const selected: AttachmentRange[] = [];
  for (const range of sorted) {
    const last = selected.at(-1);
    if (last && last.end >= range.start) last.end = Math.max(last.end, range.end);
    else selected.push({ ...range });
  }
  return selected;
}

export function attachmentSelection(attachment: Attachment): string {
  const ranges = attachment.ranges ?? [{ start: attachment.start, end: attachment.end }];
  return normalizeAttachmentRanges(ranges).map(({ start, end }) => attachment.original.slice(start, end)).join("\n\n");
}

export function matchingAttachmentSummary({ summary, start, end, ranges }: Attachment): boolean {
  return !!summary && summary.start === start && summary.end === end && summary.ranges === JSON.stringify(ranges);
}

export function attachmentText(attachment: Attachment): string {
  return attachment.useSummary && matchingAttachmentSummary(attachment) && attachment.summary
    ? attachment.summary.text : attachmentSelection(attachment);
}

export function compareSnapshotFields(current: Snapshot, previous: Snapshot) {
  const groups: Record<string, (keyof Snapshot)[]> = {
    variables: ["variables", "values"],
    context: ["project", "contextMode", "contextFields", "contextAttachments", "contextLimit", "attachments"],
    config: ["profile", "target", "budget", "template"],
    policy: ["policy", "task"],
  };
  return Object.entries(groups).flatMap(([name, fields]) => {
    const details = fields.filter((field) => JSON.stringify(current[field]) !== JSON.stringify(previous[field]))
      .map((field) => ({ name: field, original: current[field], revised: previous[field] }));
    return details.length ? [{ name, details }] : [];
  });
}

function editableHeadings(text: string): { title: string; start: number; contentStart: number }[] {
  const headings: { title: string; start: number; contentStart: number }[] = [];
  let fence = "";
  let start = 0;
  for (const line of text.split("\n")) {
    const marker = /^ {0,3}(\x60{3,}|~{3,})(.*)$/.exec(line);
    if (marker) {
      if (!fence) fence = marker[1];
      else if (marker[1][0] === fence[0] && marker[1].length >= fence.length && !marker[2].trim()) fence = "";
    } else if (!fence && (start === 0 || text.slice(start - 2, start) === "\n\n")
      && text.slice(start + line.length, start + line.length + 2) === "\n\n") {
      const heading = /^## ([^\r\n]+)$/.exec(line);
      if (heading) headings.push({ title: heading[1], start, contentStart: start + line.length + 2 });
    }
    start += line.length + 1;
  }
  return headings;
}

export function editSource(asset: StudioAsset, text: string): StudioAsset {
  if (sourceText(asset) === text) return asset;
  const headings = editableHeadings(text);
  const retained = new Set<string>();
  const sections = headings.map((heading, index): Section => {
    const prior = asset.sections.find((section) => !section.literal && section.title === heading.title && !retained.has(section.id));
    const next = headings[index + 1];
    const contentEnd = next ? next.start - 2 : text.length;
    if (prior) retained.add(prior.id);
    return { id: prior?.id ?? uid(), title: heading.title, active: true,
      required: prior?.required, kind: prior?.kind, body: text.slice(heading.contentStart, contentEnd) };
  });
  const body = headings.length ? text.slice(0, Math.max(0, headings[0].start - 2)) : text;
  const previous = asset.sections.filter((section) => !retained.has(section.id))
    .map((section) => ({ ...section, active: false }));
  if (sourceText({ ...asset, body, sections }) !== text) {
    return { ...asset, body: text, sections: asset.sections.map((section) => ({ ...section, active: false })), updated: stamp() };
  }
  return { ...asset, body, sections: [...sections, ...previous], updated: stamp() };
}

export interface Problem { code: string; severity: "error" | "warning"; subject: string }
export interface ReviewFinding {
  severity: Problem["severity"];
  quote: string;
  explanation: string;
  suggestion: string;
  replacement?: string;
}

export function reviewFindings(response: string): ReviewFinding[] {
  try {
    const unfenced = response.trim().replace(/^\x60{3}(?:json)?\s*\n|\n\x60{3}$/gi, "");
    const decoded: unknown = JSON.parse(unfenced);
    if (!Array.isArray(decoded)) return [];
    return decoded.filter((value): value is ReviewFinding => value && typeof value === "object"
      && (value.severity === "warning" || value.severity === "error") && typeof value.quote === "string"
      && typeof value.explanation === "string" && typeof value.suggestion === "string"
      && (value.replacement === undefined || typeof value.replacement === "string")).slice(0, 50);
  } catch { return []; }
}

export function applyReviewFix(source: string, finding: ReviewFinding): string | null {
  const { quote, replacement } = finding;
  if (!quote || replacement === undefined) return null;
  const at = source.indexOf(quote);
  if (at < 0 || source.lastIndexOf(quote) !== at || replacement === quote) return null;
  return source.slice(0, at) + replacement + source.slice(at + quote.length);
}

const variableName = /^[A-Za-z_]\w*$/;
const placeholder = /\\(\{\{[A-Za-z_]\w*\}\})|\{\{\s*([A-Za-z_]\w*)\s*\}\}/g;

function validVariable(variable: Variable, value: string): boolean {
  if (variable.pattern) {
    // Treat user validations as literal fragments, with no executable regular expression.
    if (!value.includes(variable.pattern)) return false;
  }
  if (variable.type === "number") return value.trim() !== "" && Number.isFinite(Number(value));
  if (variable.type === "boolean") return value === "true" || value === "false";
  if (variable.type === "date") return /^\d{4}-\d{2}-\d{2}$/.test(value) && Number.isFinite(Date.parse(value));
  const choices = variable.choices.split(/\r?\n/).filter(Boolean);
  if (variable.type === "choice") return choices.includes(value);
  if (variable.type === "choices") return value.split(",").every((part) => choices.includes(part.trim()));
  return true;
}

export function renderVariables(text: string, definitions: Variable[], scopes: Record<string, string>[]) {
  const issues: Problem[] = [];
  const problem = (code: string, subject: string) => {
    if (!issues.some((issue) => issue.code === code && issue.subject === subject)) issues.push({ code, subject, severity: "error" });
  };
  const variables = new Map<string, Variable>();
  for (const variable of definitions) {
    if (!variableName.test(variable.name)) problem("invalidVariable", variable.name);
    else if (variables.has(variable.name)) problem("duplicateVariable", variable.name);
    else variables.set(variable.name, variable);
  }
  const values = Object.assign(Object.create(null) as Record<string, string>,
    Object.fromEntries(definitions.map((variable) => [variable.name, variable.initial])), ...scopes);
  let replacements = 0;
  function expand(value: string, stack: string[]): string {
    return value.replace(placeholder, (match, escaped: string | undefined, name: string | undefined) => {
      if (escaped) return escaped;
      if (!name) return match;
      if (++replacements > 5000 || stack.length >= 20 || stack.includes(name)) { problem("cyclicVariable", name); return match; }
      const variable = variables.get(name);
      if (!variable && !Object.hasOwn(values, name)) { problem("unknownVariable", name); return match; }
      const field = values[name] ?? "";
      if (variable?.required && !field.trim()) { problem("missingVariable", name); return match; }
      const output = expand(field, [...stack, name]);
      if (variable && output && !validVariable(variable, output)) problem("invalidVariable", name);
      return output;
    });
  }
  const rendered = expand(text, []);
  for (const definition of definitions) {
    if (definition.required && !values[definition.name]?.trim()) problem("missingVariable", definition.name);
  }
  return { text: rendered, issues };
}

export function assemble(asset: StudioAsset, store: StudioStore) {
  const byId = new Map(store.assets.map((item) => [item.id, item]));
  const project = byId.get(asset.project);
  const profile = byId.get(asset.profile);
  const policy = byId.get(asset.policy);
  const template = byId.get(asset.template ?? "");
  const projectFields = project?.sections.filter((section) => section.active && (asset.contextMode !== "selected" ||
    asset.contextFields.includes(section.id))) ?? [];
  const context = !project || asset.contextMode === "none" ? "" : asset.contextMode === "brief"
    ? [project.title, project.body].filter(Boolean).join("\n\n") : sourceText({ ...project, sections: projectFields });
  const projectAttachments = asset.contextMode === "full" || asset.contextMode === "selected" ? project?.attachments ?? [] : [];
  const parts = [...projectAttachments.filter(({ id }) => asset.contextMode === "full"
    || asset.contextAttachments === undefined || asset.contextAttachments.includes(id)), ...asset.attachments].filter((part) => part.include);
  const attachmentMetrics = parts.map((part) => {
    const selected = attachmentText(part);
    const reference = [part.name, selected].filter(Boolean).join("\n");
    return { id: part.id, name: part.name, reference, tokens: estimateTokens(reference), budget: part.budget };
  });
  const references = attachmentMetrics.map(({ reference }) => reference);
  const source = sourceText(asset);
  const values = project ? { project_name: project.title, project_context: context, ...projectFieldValues(project) } : {};
  const declaredContext = /(?<!\\)\{\{\s*project_context\s*\}\}/.test(source);
  const combined = [source, declaredContext ? "" : context, policy ? sourceText(policy) : ""].filter(Boolean).join("\n\n");
  const overridden = new Set(asset.variables.map(({ name }) => name));
  const definitions = [...(template?.variables.filter(({ name }) => !overridden.has(name)) ?? []), ...asset.variables];
  const expanded = renderVariables(combined, definitions, [store.globals, values, profile?.values ?? {}, template?.values ?? {}, asset.values]);
  const text = [expanded.text, ...references].filter(Boolean).join("\n\n");
  const metrics = { source: estimateTokens(source), context: estimateTokens(context), attachments: estimateTokens(references.join("\n")),
    total: estimateTokens(text) };
  return { ...expanded, text, metrics, context, references, attachmentMetrics };
}

export function inspect(asset: StudioAsset, store: StudioStore): Problem[] {
  const rendered = assemble(asset, store);
  const problems = [...rendered.issues];
  const add = (code: string, subject: string, severity: Problem["severity"] = "warning") => problems.push({ code, subject, severity });
  if (!rendered.text.trim()) add("empty", asset.title);
  if (rendered.metrics.total > asset.budget) add("budget", String(asset.budget), "error");
  const contextTokens = estimateTokens([rendered.context, ...rendered.references].filter(Boolean).join("\n\n"));
  if (asset.contextLimit && contextTokens > asset.contextLimit) add("budget", contextTokens + " / " + asset.contextLimit, "error");
  for (const part of rendered.attachmentMetrics) {
    if (part.budget && part.tokens > part.budget) add("budget", part.name + " (" + part.tokens + " / " + part.budget + ")", "error");
  }
  if (sensitiveText(rendered.text)) add("sensitive", "", "error");
  for (const id of [asset.project, asset.profile, asset.policy, asset.template ?? ""].filter(Boolean)) {
    if (!store.assets.some((item) => item.id === id)) add("reference", id, "error");
  }
  const seen = new Set<string>();
  for (const section of asset.sections.filter((item) => item.active)) {
    const body = section.body.trim().replace(/\s+/g, " ");
    if (!body) add("empty", section.title, section.required ? "error" : "warning");
    if (body && seen.has(body)) add("duplicate", section.title);
    seen.add(body);
  }
  return problems;
}

export function compactPrompt(text: string): string {
  const normalized = text.replace(/\r\n?/g, "\n");
  const tokens = lexer(normalized);
  // Keep source intact if the Markdown lexer normalized any content itself.
  if (tokens.map(({ raw }) => raw).join("") !== normalized) return text;
  const parts: { type: string; raw: string }[] = [];
  let previousParagraph: string | undefined;
  for (const { type, raw } of tokens) {
    if (type === "space") {
      if (parts.at(-1)?.type !== "space") parts.push({ type, raw: raw.replace(/\n(?:[ \t]*\n){2,}/g, "\n\n") });
      continue;
    }
    // Repeated prose in one section is redundant. Code, nested constructs and
    // identical text in different sections can have independent meanings.
    const paragraph = type === "paragraph" && /^[\p{L}\p{N}]/u.test(raw) ? raw.trimEnd() : undefined;
    if (paragraph && paragraph === previousParagraph) continue;
    previousParagraph = paragraph;
    parts.push({ type, raw });
  }
  if (parts.at(-1)?.type === "space") parts.pop();
  const last = parts.at(-1);
  if (last?.type === "paragraph") last.raw = last.raw.trimEnd();
  const compressed = parts.map(({ raw }) => raw).join("");
  return text.includes("\r\n") && !/\r(?!\n)|(?<!\r)\n/.test(text) ? compressed.replaceAll("\n", "\r\n") : compressed;
}

export function requiredEvidence(asset: Snapshot, candidate: string): string[] {
  const normalized = candidate.replace(/\s+/g, " ").toLocaleLowerCase();
  const explicit = asset.sections.filter((section) => section.active && (section.required ||
    ["Objective", "Requirements", "Permissions", "Constraints", "Prohibitions", "Testing", "Acceptance Criteria", "Deliverables"].includes(section.kind ?? section.title)))
    .map((section) => section.body);
  const prose = asset.body.split(/\r?\n/).filter((line) =>
    /\b(?:must|must not|never|only if|required|do not|acceptance criteria)\b/i.test(line) || /必须|不得|严禁|禁止|驗收|验收/.test(line));
  const requirements = [...new Set([...explicit, ...prose].flatMap((block) => block.split(/\r?\n/).map((line) => line.trim())))];
  return requirements.filter((line) => line && !/^\{\{\s*\w+\s*\}\}$/.test(line)
    && !normalized.includes(line.replace(/\s+/g, " ").toLocaleLowerCase()));
}

export function parseStore(raw: string): StudioStore {
  if (raw.length > 15_000_000) throw new Error("resource_limit");
  const document = parseDocument(raw, { uniqueKeys: true });
  if (document.errors.length) throw new Error("invalid_asset");
  const value: unknown = document.toJS({ maxAliasCount: 0 });
  if (!isRecord(value) || value.schemaVersion !== 1 || !Array.isArray(value.assets) || value.assets.length > 500) throw new Error("invalid_asset");
  const known = new Set<string>();
  const assets = value.assets.map((item) => {
    if (!isRecord(item) || !stringField(item.id) || known.has(item.id) || !assetKinds.includes(item.kind as AssetKind)
      || !stringField(item.created) || !stringField(item.updated) || !stringField(item.folder) || !strings(item.tags)
      || typeof item.favorite !== "boolean" || !validSnapshot(item)
      || !Array.isArray(item.revisions) || item.revisions.length > 300
      || !item.revisions.every((revision) => isRecord(revision) && stringField(revision.id) && stringField(revision.date)
        && stringField(revision.note) && validSnapshot(revision.snapshot))) throw new Error("invalid_asset");
    known.add(item.id);
    return item as unknown as StudioAsset;
  });
  return { schemaVersion: 1, assets, globals: stringMap(value.globals) ? value.globals : {} };
}

const isRecord = (value: unknown): value is Record<string, unknown> => !!value && typeof value === "object" && !Array.isArray(value);
const stringField = (value: unknown): value is string => typeof value === "string";
const strings = (value: unknown): value is string[] => Array.isArray(value) && value.every(stringField);
const stringMap = (value: unknown): value is Record<string, string> => isRecord(value) && Object.values(value).every(stringField);

function validSnapshot(value: unknown): boolean {
  if (!isRecord(value) || !["title", "body", "project", "profile", "policy", "target", "task", "testInput", "assertions"]
    .every((key) => stringField(value[key])) || typeof value.budget !== "number" || !Number.isFinite(value.budget)
    || !["none", "brief", "full", "selected"].includes(String(value.contextMode)) || !strings(value.contextFields)
    || !stringMap(value.values) || (value.template !== undefined && !stringField(value.template))
    || (value.contextAttachments !== undefined && !strings(value.contextAttachments))
    || (value.contextLimit !== undefined && !validBudget(value.contextLimit))) return false;
  const arrays = ["sections", "variables", "attachments", "nodes"] as const;
  if (arrays.some((key) => !Array.isArray(value[key]))) return false;
  return (value.sections as unknown[]).every((section) => isRecord(section) && stringField(section.id) &&
    stringField(section.title) && stringField(section.body) && typeof section.active === "boolean")
    && (value.variables as unknown[]).every((field) => isRecord(field) && ["name", "label", "initial", "choices", "help"].every((key) => stringField(field[key]))
      && variableTypes.includes(field.type as Variable["type"]) && typeof field.required === "boolean")
    && (value.attachments as unknown[]).every(validAttachment)
    && (value.nodes as unknown[]).every((node) => isRecord(node) && ["id", "name", "role", "platform", "task", "context", "scope",
        "tools", "forbidden", "path", "input", "output", "acceptance"].every((key) => stringField(node[key]))
      && strings(node.dependsOn) && Number.isFinite(node.x) && Number.isFinite(node.y)
      && ["checks", "handoff", "template"].every((key) => node[key] === undefined || stringField(node[key])));
}

function validBudget(value: unknown): boolean {
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
}

function validAttachment(part: unknown): boolean {
  if (!isRecord(part) || !stringField(part.id) || !stringField(part.name) || !stringField(part.original)
    || typeof part.include !== "boolean" || (part.budget !== undefined && !validBudget(part.budget))) return false;
  const length = (part.original as string).length;
  const validRange = (range: unknown) => isRecord(range) && typeof range.start === "number" && typeof range.end === "number"
    && Number.isSafeInteger(range.start) && Number.isSafeInteger(range.end) && range.start >= 0 && range.start <= range.end && range.end <= length;
  return validRange(part) && (part.ranges === undefined || Array.isArray(part.ranges) && part.ranges.length <= 100 && part.ranges.every(validRange))
    && (part.summary === undefined || isRecord(part.summary) && stringField(part.summary.text) && stringField(part.summary.model)
      && validRange(part.summary) && (part.summary.ranges === undefined || stringField(part.summary.ranges)));
}

export function mergeStores(current: StudioStore, imported: StudioStore): StudioStore {
  const existing = new Map(current.assets.map((item) => [item.id, item]));
  const remap = new Map<string, string>();
  const additions = imported.assets.filter((item) => {
    const previous = existing.get(item.id);
    if (!previous) return true;
    if (JSON.stringify(previous) === JSON.stringify(item)) return false;
    remap.set(item.id, uid());
    return true;
  });
  const ref = (id: string) => remap.get(id) ?? id;
  const snapshotRefs = <T extends Snapshot>(item: T): T =>
    ({ ...item, project: ref(item.project), profile: ref(item.profile), policy: ref(item.policy),
      nodes: item.nodes.map((node) => node.template ? { ...node, template: ref(node.template) } : node),
      ...(item.template !== undefined && { template: ref(item.template) }) });
  return { schemaVersion: 1, assets: [...current.assets, ...additions.map((item) => ({
    ...snapshotRefs(item), id: ref(item.id),
    revisions: item.revisions.map((version) => ({ ...version, snapshot: snapshotRefs(version.snapshot) })),
  }))], globals: { ...imported.globals, ...current.globals } };
}

export function storeText(store: StudioStore, format: "json" | "yaml"): string {
  return format === "yaml" ? stringify(store, { aliasDuplicateObjects: false }) : JSON.stringify(store, null, 2) + "\n";
}

export function assetSubset(store: StudioStore, roots: string[]): StudioStore {
  const assets = new Map(store.assets.map((item) => [item.id, item]));
  const included = new Set<string>();
  const pending = [...roots];
  while (pending.length) {
    const id = pending.pop()!;
    const item = assets.get(id);
    if (!item || included.has(id)) continue;
    included.add(id);
    for (const value of [item, ...item.revisions.map((entry) => entry.snapshot)]) {
      for (const reference of [value.project, value.profile, value.policy, value.template, ...value.nodes.map((node) => node.template)]) {
        if (reference && !included.has(reference)) pending.push(reference);
      }
    }
  }
  return { ...store, assets: store.assets.filter(({ id }) => included.has(id)) };
}

export function searchAssets(store: StudioStore, query: string, kind = ""): StudioAsset[] {
  const needles = query.toLocaleLowerCase().split(/\s+/).filter(Boolean);
  return store.assets.filter((asset) => {
    if (kind && kind !== asset.kind) return false;
    if (!needles.length) return true;
    const text = [asset.title, asset.folder, ...asset.tags, sourceText(asset), asset.testInput,
      ...asset.revisions.map((revision) => revision.note + " " + sourceText(revision.snapshot)),
      ...asset.nodes.flatMap((node) => [node.name, node.task, node.role])].join("\n").toLocaleLowerCase();
    return needles.every((word) => text.includes(word));
  }).sort((first, second) => second.updated.localeCompare(first.updated));
}

export function orderedWorkflow(nodes: GraphNode[]) {
  const rank = new Map<string, number>();
  const waiting = new Map(nodes.map((node) => [node.id, node]));
  const problems: Problem[] = [];
  for (const node of nodes) {
    if (!node.task.trim() || !node.output.trim()) problems.push({ code: "workflowMissing", severity: "warning", subject: node.name });
    if (node.dependsOn.some((dependency) => !waiting.has(dependency)) || expandWorkflowArtifacts(node, waiting).missing.length) {
      problems.push({ code: "workflowReference", severity: "error", subject: node.name });
    }
  }
  const groups: GraphNode[][] = [];
  while (waiting.size) {
    const available = [...waiting.values()].filter((node) => node.dependsOn.every((dependency) => rank.has(dependency)));
    if (!available.length) {
      problems.push({ code: "workflowCycle", severity: "error", subject: [...waiting.values()].map((node) => node.name).join(", ") });
      break;
    }
    const paths = new Set<string>();
    for (const node of available) {
      rank.set(node.id, groups.length);
      waiting.delete(node.id);
      const path = node.path.toLocaleLowerCase().replace(/\\/g, "/").replace(/\/+$/, "");
      if (path && [...paths].some((value) => value === path || value.startsWith(path + "/") || path.startsWith(value + "/"))) {
        problems.push({ code: "workflowConflict", severity: "warning", subject: node.name });
      }
      if (path) paths.add(path);
    }
    groups.push(available);
  }
  return { groups, problems };
}

export function newWorkflowNode(name: string, position: number): GraphNode {
  return { id: uid(), name, role: "", platform: "generic-coding", task: "", context: "", scope: "", tools: "",
    forbidden: "", path: "", input: "", output: "", acceptance: "", dependsOn: [],
    x: 30 + position % 3 * 164, y: 30 + Math.floor(position / 3) * 95 };
}

const artifactReference = /\{\{artifact:([^}]+)\}\}/g;

export function expandWorkflowArtifacts(node: GraphNode, nodes: Map<string, GraphNode>) {
  const missing = new Set<string>();
  const expand = (text: string) => text.replace(artifactReference, (match, id: string) => {
    const producer = nodes.get(id);
    if (!node.dependsOn.includes(id) || !producer?.output.trim()) {
      missing.add(id);
      return match;
    }
    return producer.name + " – " + producer.output.trim();
  });
  const input = expand(node.input);
  const handoff = expand(node.handoff ?? "");
  return { input, handoff, missing: [...missing] };
}
