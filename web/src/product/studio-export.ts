import { strToU8, zipSync } from "fflate";
import { stringify } from "yaml";
import { assetSubset, emptyStore, expandWorkflowArtifacts, orderedWorkflow, sourceText, type StudioAsset, type StudioStore } from "./studio-domain";

export const targetProfiles = [
  { id: "codex", name: "Codex", path: "AGENTS.md", guidance: "Organize into repository scope, local commands, permissions and acceptance checks. Preserve nested workspace boundaries.", spec: "https://developers.openai.com/codex/guides/agents-md" },
  { id: "chatgpt", name: "ChatGPT", guidance: "Make the user objective, source context and response format explicit." },
  { id: "claude-code", name: "Claude Code", path: "CLAUDE.md", guidance: "Separate persistent project conventions from the immediate task. Keep critical scope and quality checks easy to scan.", spec: "https://code.claude.com/docs/en/memory" },
  { id: "claude", name: "Claude", guidance: "Make document and example boundaries explicit and keep original source references." },
  { id: "cursor", name: "Cursor", path: ".cursor/rules/cleantext.mdc",
    guidance: "Provide repository and file scope with concise verification steps.", spec: "https://cursor.com/docs/context/rules" },
  { id: "copilot", name: "GitHub Copilot", path: ".github/copilot-instructions.md", guidance: "Use portable Markdown project instructions with build, test and review commands.", spec: "https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions" },
  { id: "gemini", name: "Gemini", guidance: "Separate source material from the required output and retain citation requirements." },
  { id: "gemini-cli", name: "Gemini CLI", path: "GEMINI.md", guidance: "Locate enduring project context in GEMINI.md. Keep task steps and file scope distinct.", spec: "https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md" },
  { id: "deepseek", name: "DeepSeek", guidance: "Use direct instructions, targeted examples and explicit response constraints." },
  { id: "qwen", name: "Qwen", guidance: "Constrain context to the relevant material and specify the answer language." },
  { id: "windsurf", name: "Windsurf", guidance: "Describe workspace context, allowed file changes and verification." },
  { id: "generic-coding", name: "Generic Coding Agent", guidance: "State allowed paths, engineering boundaries, tests and deliverables." },
  { id: "generic", name: "Generic Assistant", guidance: "State objective, context, constraints and response format." },
  { id: "image", name: "Image generation", guidance: "Describe composition, lighting, subject, aspect ratio and relevant reference assets." },
] as const;

export function targetProfile(id: string) { return targetProfiles.find((profile) => profile.id === id) ?? targetProfiles[11]; }

export function adaptPrompt(id: string, source: string, customGuidance = ""): string {
  const profile = targetProfile(id);
  return ["# " + profile.name, profile.guidance, customGuidance, source].filter(Boolean).join("\n\n");
}

export function engineeringPath(id: string): string {
  const profile = targetProfile(id);
  return "path" in profile ? profile.path : "instructions.md";
}

export function engineeringFile(id: string, source: string, projectRules = "") {
  const path = engineeringPath(id);
  const text = adaptPrompt(id, source, projectRules);
  return {
    path,
    text: id === "cursor" ? "---\n" + stringify({ alwaysApply: false }).trimEnd() + "\n---\n\n" + text : text,
  };
}

export function engineeringFiles(ids: string[], source: string, projectRules = "") {
  const files: Record<string, string> = {};
  for (const id of new Set(ids.map((target) => targetProfile(target).id))) {
    const artifact = engineeringFile(id, source, projectRules);
    files[id + "/" + artifact.path] = artifact.text;
  }
  return files;
}

export const skillDirectories = ["references", "assets", "scripts"] as const;
export type SkillDirectory = typeof skillDirectories[number];
type SkillFiles = Record<string, string | Uint8Array>;

export function skillResourcePath(skill: string, directory: SkillDirectory, name: string) {
  if (!/^[A-Za-z0-9][A-Za-z0-9_.-]{0,119}$/.test(name) || !skillDirectories.includes(directory)
    || name.endsWith(".") || /^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)/i.test(name)) throw new Error("invalid_resource");
  return skill + "/" + directory + "/" + name;
}

export function skillFiles(name: string, description: string, body: string, resources: {
  name: string; content: string; directory?: SkillDirectory;
}[]) {
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name) || name.length > 64 || !description.trim() || description.length > 1024) {
    throw new Error("invalid_skill");
  }
  const files: Record<string, string> = {
    [name + "/SKILL.md"]: "---\n" + stringify({ name, description }).trimEnd() + "\n---\n\n" + body,
  };
  const used = new Set<string>();
  for (const resource of resources) {
    const path = skillResourcePath(name, resource.directory ?? "references", resource.name);
    if (used.has(path.toLowerCase())) throw new Error("duplicate_resource");
    used.add(path.toLowerCase());
    files[path] = resource.content;
  }
  return files;
}

export function packSkillResources(name: string, textFiles: Record<string, string>, assets: { name: string; bytes: Uint8Array }[]): SkillFiles {
  const files: SkillFiles = { ...textFiles };
  const used = new Set(Object.keys(textFiles).map((key) => key.toLowerCase()));
  for (const asset of assets) {
    const path = skillResourcePath(name, "assets", asset.name);
    if (used.has(path.toLowerCase())) throw new Error("duplicate_resource");
    files[path] = asset.bytes;
    used.add(path.toLowerCase());
  }
  return files;
}

export function buildZip(files: SkillFiles): ArrayBuffer {
  const zipped = zipSync(Object.fromEntries(Object.entries(files)
    .map(([name, content]) => [name, typeof content === "string" ? strToU8(content) : content])));
  return new Uint8Array(zipped).buffer;
}

export function workflowFiles(asset: StudioAsset, common = sourceText(asset), store: StudioStore = emptyStore) {
  const { groups, problems } = orderedWorkflow(asset.nodes);
  if (problems.some((issue) => issue.severity === "error")) throw new Error("invalid_workflow");
  const files: Record<string, string> = {};
  const labels = new Map(asset.nodes.map((node) => [node.id, node]));
  const templates = new Map(store.assets.filter(({ kind }) => kind === "template").map((item) => [item.id, sourceText(item)]));
  for (const [group, nodes] of groups.entries()) {
    for (const [position, node] of nodes.entries()) {
      const { input, handoff } = expandWorkflowArtifacts(node, labels);
      const template = node.template ? templates.get(node.template) : undefined;
      if (node.template && template === undefined) throw new Error("invalid_workflow_template");
      const sections = [
        ["Role", node.role], ["Task", node.task], ["Context", [common, node.context].filter(Boolean).join("\n\n")],
        ["Scope", node.scope], ["Tools", node.tools], ["Prohibitions", node.forbidden], ["Workspace", node.path],
        ["Input", input], ["Template", template], ["Deliverables", node.output], ["Testing", node.checks],
        ["Acceptance Criteria", node.acceptance], ["Handoff", handoff],
        ["Dependencies", node.dependsOn.map((id) => labels.get(id)?.name).join(", ")],
        ["Upstream artifacts", node.dependsOn.map((id) => labels.get(id)).filter((upstream) => upstream?.output.trim())
          .map((upstream) => "- " + upstream?.name + ": " + upstream?.output).join("\n")],
      ];
      files["nodes/" + (group + 1) + "-" + (position + 1) + ".md"] = adaptPrompt(node.platform, "# " + node.name + "\n\n" +
        sections.filter(([, value]) => !!value).map(([key, value]) => "## " + key + "\n\n" + value).join("\n\n"));
    }
  }
  files["WORKFLOW.md"] = "# " + asset.title + "\n\n" + common + "\n\n" + groups
    .map((group, index) => (index + 1) + ". " + group.map((node) => node.name).join(" · ")).join("\n") +
    "\n\nReview all declared deliverables and acceptance criteria before integration.\n";
  files["HANDOFF.md"] = "# Handoff and acceptance\n\n" + groups.flatMap((group) => group.map((node) => {
    const { input, handoff } = expandWorkflowArtifacts(node, labels);
    return [
      "## " + node.name, input && "Input\n\n" + input, node.output && "Deliverables\n\n" + node.output,
      handoff && "Handoff\n\n" + handoff, node.checks && "Testing\n\n" + node.checks,
      node.acceptance && "Acceptance criteria\n\n" + node.acceptance,
    ].filter(Boolean).join("\n\n");
  })).join("\n\n") + "\n";
  files["WORKSPACES.md"] = "# Workspace assignments\n\n" + groups.flatMap((group) => group.map((node) => [
    "## " + node.name, node.path, node.scope, node.forbidden,
  ].filter(Boolean).join("\n\n"))).join("\n\n") + "\n";
  files["COORDINATOR.md"] = "# Coordinate " + asset.title + "\n\n" + common +
    "\n\nUse WORKFLOW.md for execution order, WORKSPACES.md for ownership, and HANDOFF.md for inputs and acceptance evidence. " +
    "Use the node instructions under nodes/ and trace each deliverable back to the applicable acceptance criteria.\n";
  const portable = assetSubset({ ...store, assets: [asset, ...store.assets.filter(({ id }) => id !== asset.id)] }, [asset.id]);
  files["workflow.json"] = JSON.stringify({
    ...portable, title: asset.title, context: common, nodes: asset.nodes, order: groups.map((group) => group.map(({ id }) => id)),
  }, null, 2) + "\n";
  return files;
}
