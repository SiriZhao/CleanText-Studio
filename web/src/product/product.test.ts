// @vitest-environment jsdom
import { unzipSync, strFromU8 } from "fflate";
import { describe, expect, it } from "vitest";
import { documentPreview } from "./MarkdownPreview";
import { sampleDocument } from "./sample-document";
import { applyWritingSelection, missingWritingProtection, prepareWritingRequest, proofreadingChange, protectWriting, writingDiff, writingInstructions } from "./writing-tools";
import { applyReviewFix, assemble, attachmentText, compactPrompt, compareSnapshotFields, editSource, emptyStore, inspect, mergeStores, newAsset, newWorkflowNode,
  orderedWorkflow, parseStore, recordRevision, renderVariables, requiredEvidence, restoreRevision, reviewFindings, sourceText, storeText } from "./studio-domain";
import { adaptPrompt, buildZip, engineeringFile, engineeringFiles, engineeringPath, packSkillResources, skillFiles, workflowFiles } from "./studio-export";
import { checkAssertions } from "./assertion-rules";
import { officialTemplates, templateCategories } from "./prompt-templates";
import { policyGuidance } from "./prompt-policy";
import { updateProjectField } from "./project-context";

describe("document preview and writing", () => {
  it("blocks sensitive source and rendered instructions before a cloud writing request can be confirmed", () => {
    const settings = { instruction: "", audience: "", language: "", length: "", goal: "", style: "", structure: "", intensity: "" };
    const sensitive = "password=examplePassword123";
    const code = "\x60" + sensitive + "\x60";
    expect(protectWriting(code, [], ["code"]).text).not.toContain(sensitive);
    expect(prepareWritingRequest("cloud", code, "polish", settings, ["code"], [])).toBeUndefined();
    expect(prepareWritingRequest("byok", "Safe selection", "custom", { ...settings, instruction: sensitive }, [], [])).toBeUndefined();
    expect(prepareWritingRequest(undefined, "Safe selection", "style", { ...settings, audience: sensitive }, [], [])).toBeUndefined();
    const offline = prepareWritingRequest("local", code, "polish", settings, ["code"], []);
    expect(offline?.cloud).toBe(false);
    expect(offline?.restore(offline.text)).toEqual({ text: code, lost: [] });
    const cloud = prepareWritingRequest("byok", "Safe selection", "polish", { ...settings, audience: sensitive }, [], []);
    expect(cloud?.cloud).toBe(true);
    expect(cloud?.system).not.toContain(sensitive);
    expect(cloud?.text).toBe("Safe selection");
  });

  it("renders the sample structure and refuses HTML, remote images and links", () => {
    const preview = documentPreview(sampleDocument("zh_CN") + '\n\n<img src="https://example.test/a" onerror="alert(1)">\n\n![x](https://example.test/x)\n\n[x](javascript:alert(1))');
    expect(preview).toContain("<table>");
    expect(preview.match(/<math\b/g)).toHaveLength(3);
    expect(preview).toContain("<blockquote>");
    expect(preview).toContain("<mover ");
    expect(preview).toContain("<semantics>");
    expect(preview).toContain("水质观测笔记");
    expect(preview).not.toMatch(/<img|onerror|javascript:/);
  });

  it("protects literals, detects token deletion or duplication, and rejects stale edits", () => {
    const original = "Cite Zhang and preserve 12.5°C, $x_i$, and [2].";
    const masked = protectWriting(original, ["Zhang"], true);
    expect(masked.text).not.toContain("$x_i$");
    expect(masked.restore(masked.text)).toEqual({ text: original, lost: [] });
    expect(masked.restore(masked.text + masked.text).lost.length).toBeGreaterThan(1);
    expect(applyWritingSelection("alpha beta", "alpha beta", 6, 10, "gamma")).toBe("alpha gamma");
    expect(applyWritingSelection("changed", "alpha beta", 6, 10, "gamma")).toBeNull();
  });

  it("lets users protect independent kinds and revalidates edits before applying them", () => {
    const original = "# Results\n- Water: 12 kg and 12 kg\n\n| A | B |\n\nNew York measures $x_i$.";
    const active = ["numbers", "math", "names"] as const;
    const masked = protectWriting(original, [], active);
    expect(masked.text).toContain("# Results\n- Water:");
    expect(masked.text).toContain("| A | B |");
    expect(masked.text).not.toMatch(/12 kg|New York|\$x_i\$/);
    expect(masked.restore(masked.text).lost).toEqual([]);
    expect(missingWritingProtection(original, original.replace("12 kg", "120 kg"), [], active)).toContain("12 kg");
    expect(missingWritingProtection(original, original + " New York", [], active)).toContain("New York");
    expect(missingWritingProtection(original, original.replace("Water", "Weight"), [], active)).toEqual([]);
    expect(masked.restore(masked.text + " CLEANTEXT_KEEP_999_END").lost.length).toBeGreaterThan(0);
  });

  it("keeps whitespace in both sides of the diff", () => {
    const before = "paragraph  one\n\nSecond line.";
    const after = "paragraph two\n\nSecond line.";
    for (const mode of ["words", "lines", "paragraphs"] as const) {
      const changes = writingDiff(before, after, mode);
      expect(changes.map((item) => item.original).join("")).toBe(before);
      expect(changes.map((item) => item.replacement).join("")).toBe(after);
    }
    expect(writingInstructions("expand", { instruction: "", audience: "", language: "", length: "300 words",
      goal: "", style: "", structure: "", intensity: "" })).toContain("Do not add data");
    expect(proofreadingChange("Word", "word")).toBe("case");
    expect(proofreadingChange("words", "words!")).toBe("punctuation");
  });
});

describe("Prompt Studio", () => {
  const variable = { name: "team", label: "", type: "text" as const, initial: "default", required: true, choices: "", help: "" };
  it("applies scope precedence, preserves escapes and diagnoses variable cycles", () => {
    const rendered = renderVariables("{{team}} \\{{team}} {{x}}", [variable], [
      { team: "global" }, { team: "project" }, { team: "local", x: "{{y}}", y: "{{x}}" },
    ]);
    expect(rendered.text).toMatch(/^local {{team}}/);
    expect(rendered.issues.map((item) => item.code)).toContain("cyclicVariable");
  });

  it("assembles selected project context and detects credentials", () => {
    const project = newAsset("project", "Publishing", { body: "Context introduction", values: { team: "core" } });
    const prompt = newAsset("prompt", "Requirements", { body: "Ask {{team}}", project: project.id, contextMode: "brief",
      variables: [variable], attachments: [{ id: "readme", name: "README.md", original: "abcdef", include: true, start: 2, end: 4 }] });
    const store = { ...emptyStore, assets: [project, prompt] };
    expect(assemble(prompt, store).text).toContain("Ask core");
    expect(assemble(prompt, store).text).toContain("README.md\ncd");
    expect(inspect({ ...prompt, body: "password=examplePassword123" }, store).map((item) => item.code)).toContain("sensitive");
  });

  it("uses approved attachment summaries only for the selected source range", () => {
    const attachment = { id: "1", name: "README.md", original: "abcde", start: 0, end: 5, include: true,
      summary: { start: 0, end: 5, text: "short", model: "local" }, useSummary: true };
    expect(attachmentText(attachment)).toBe("short");
    expect(attachmentText({ ...attachment, end: 3 })).toBe("abc");
    const prompt = newAsset("prompt", "Attachment", { body: "Task", attachments: [attachment] });
    expect(assemble(prompt, { ...emptyStore, assets: [prompt] }).text).toBe("Task\n\nREADME.md\nshort");
  });

  it("keeps separate attachment passages, explicit project selection and token budgets", () => {
    const attachment = { id: "1", name: "README.md", original: "keep exclude preserve", start: 0, end: 21, include: true,
      ranges: [{ start: 13, end: 21 }, { start: 0, end: 4 }], budget: 1 };
    const project = newAsset("project", "Publishing", { attachments: [attachment] });
    const prompt = newAsset("prompt", "Attachment", {
      body: "Review.", project: project.id, contextMode: "selected", contextAttachments: [attachment.id], contextLimit: 2,
    });
    const store = { ...emptyStore, assets: [project, prompt] };
    expect(attachmentText(attachment)).toBe("keep\n\npreserve");
    expect(assemble(prompt, store).text).toContain("README.md\nkeep\n\npreserve");
    expect(inspect(prompt, store).filter(({ code }) => code === "budget")).toHaveLength(2);
    expect(assemble({ ...prompt, contextAttachments: [] }, store).references).toEqual([]);
    expect(parseStore(storeText(store, "json")).assets[1].contextLimit).toBe(2);
  });

  it("applies an AI review replacement only at an exact, unique match", () => {
    const finding = { severity: "warning", quote: "check later", explanation: "Vague", suggestion: "Provide a command", replacement: "Run npm test" };
    const response = String.fromCharCode(96).repeat(3) + "json\n" + JSON.stringify([finding]) + "\n" + String.fromCharCode(96).repeat(3);
    const [parsed] = reviewFindings(response);
    expect(parsed).toEqual(finding);
    expect(applyReviewFix("First, check later.", parsed)).toBe("First, Run npm test.");
    expect(applyReviewFix("check later, then check later", parsed)).toBeNull();
    expect(reviewFindings("unstructured response")).toEqual([]);
  });

  it("expands global, project, profile, template and task bindings in order", () => {
    const project = newAsset("project", "Study", { values: { team: "project" } });
    const profile = newAsset("profile", "Review", { values: { team: "profile" } });
    const template = newAsset("template", "Report", { variables: [variable], values: { team: "template" } });
    const prompt = newAsset("prompt", "Task", {
      body: "{{team}}", project: project.id, profile: profile.id, template: template.id,
    });
    const store = { ...emptyStore, assets: [project, profile, template, prompt], globals: { team: "global" } };
    expect(assemble(prompt, store).text).toBe("template");
    expect(assemble({ ...prompt, values: { team: "task" } }, store).text).toBe("task");
    expect(assemble({ ...prompt, template: "" }, store).text).toBe("profile");
  });

  it("expands instruction variables and preserves template syntax in attachment excerpts", () => {
    const original = "Example: {{team}}, {{unknown}}, and \\{{literal}}";
    const prompt = newAsset("prompt", "Task", {
      body: "Contact {{team}}.",
      attachments: [{ id: "readme", name: "README.md", original, start: 0, end: original.length, include: true }],
    });
    const store = { ...emptyStore, assets: [prompt], globals: { team: "editorial" } };
    const assembled = assemble(prompt, store);
    expect(assembled.text).toBe("Contact editorial.\n\nREADME.md\n" + original);
    expect(assembled.issues).toEqual([]);
    expect(assembled.metrics.total).toBeGreaterThan(assembled.metrics.source);
  });

  it("injects explicitly referenced project context once and still checks requirements in source text", () => {
    const project = newAsset("project", "Documentation", { body: "Fixed reference." });
    const asset = newAsset("prompt", "Task", { project: project.id, contextMode: "full",
      body: "Never replace local files.\n\n{{project_context}}" });
    const store = { ...emptyStore, assets: [project, asset] };
    expect(assemble(asset, store).text).toBe("Never replace local files.\n\nFixed reference.");
    expect(requiredEvidence(asset, "Fixed reference.")).toEqual(["Never replace local files."]);
  });

  it("adds reusable project fields to context selectively and supports named bindings", () => {
    const project = newAsset("project", "Technical documentation");
    Object.assign(project, updateProjectField(project, "build_commands", "Build commands", "npm run build"));
    Object.assign(project, updateProjectField(project, "restricted_paths", "Excluded paths", "reports/private"));
    const prompt = newAsset("prompt", "Build", { project: project.id, body: "Use {{build_commands}}.",
      contextMode: "selected", contextFields: ["project:build_commands"] });
    const library = { ...emptyStore, assets: [project, prompt] };
    expect(assemble(prompt, library).text).toContain("Use npm run build.");
    expect(assemble(prompt, library).context).toContain("## Build commands");
    expect(assemble(prompt, library).text).not.toContain("reports/private");
    const changed = updateProjectField(project, "build_commands", "Build commands", "");
    expect(changed.sections?.map((section) => section.id)).toEqual(["project:restricted_paths"]);
  });

  it("round trips JSON/YAML and keeps project references across conflicting imports", () => {
    const project = newAsset("project", "Core");
    const asset = newAsset("prompt", "Task", { project: project.id, body: "Preserve all requirements." });
    const original = { ...emptyStore, assets: [project, asset] };
    expect(parseStore(storeText(original, "yaml"))).toEqual(original);
    const merged = mergeStores({ ...emptyStore, assets: [{ ...project, title: "Existing" }] }, parseStore(storeText(original, "json")));
    const imported = merged.assets.find((item) => item.kind === "prompt");
    expect(merged.assets.find((item) => item.id === imported?.project)?.title).toBe("Core");
    expect(() => parseStore('{"schemaVersion":2,"assets":[]}')).toThrow();
  });

  it("keeps revision history and preserves unsupported syntax in source mode", () => {
    const initial = newAsset("prompt", "Task", { body: "Initial" });
    const saved = recordRevision(initial, "Original");
    const literal = "# Heading\n\n" + String.fromCharCode(96).repeat(3) + "md\n## Code\n" + String.fromCharCode(96).repeat(3);
    const edited = editSource(saved, literal);
    expect(sourceText(edited)).toBe(literal);
    expect(restoreRevision(edited, saved.revisions[0]).revisions).toHaveLength(2);
    expect(compactPrompt("A\n\n\nB  \n")).toBe("A\n\nB");
  });

  it("compacts repeated prose without merging separate scopes or editing Markdown literals", () => {
    const prose = "Never replace {{original_file}}.";
    const fence = String.fromCharCode(96).repeat(3);
    const code = [fence + "txt", prose, "", "", prose, fence].join("\n");
    const literal = "First line  \nSecond line";
    const headings = ["## Source files", "## Archive"];
    const original = [headings[0], prose, prose, literal, code, headings[1], prose].join("\n\n\n").replaceAll("\n", "\r\n");
    const expected = [headings[0], prose, literal, code, headings[1], prose].join("\n\n").replaceAll("\n", "\r\n");
    expect(compactPrompt(original)).toBe(expected);
    expect(compactPrompt(expected)).toBe(expected);
  });

  it("retains structured section identity and metadata during free-text edits", () => {
    const objective = { id: "objective", title: "Objective", body: "Ship a working build.", active: true, required: true };
    const constraints = { id: "constraints", title: "Constraints", body: "Keep local files.", active: true };
    const initial = newAsset("prompt", "Release", { sections: [objective, constraints] });
    const fence = String.fromCharCode(96).repeat(3);
    const text = "## Objective\n\nShip a tested build.\n\n" + fence + "md\n\n## Constraints\n\nExample code\n" + fence;
    const edited = editSource(initial, text);
    expect(sourceText(edited)).toBe(text);
    expect(edited.sections).toHaveLength(2);
    expect(edited.sections[0]).toMatchObject({ id: objective.id, required: true });
    expect(edited.sections[1]).toMatchObject({ id: constraints.id, active: false });
  });

  it("shows changed revision configuration alongside the textual diff", () => {
    const original = newAsset("prompt", "Refine", { target: "codex", values: { name: "first" }, budget: 1200 });
    const revised = { ...original, target: "claude-code", values: { name: "second" }, body: "New body" };
    expect(compareSnapshotFields(original, revised)).toEqual([
      { name: "variables", details: [{ name: "values", original: { name: "first" }, revised: { name: "second" } }] },
      { name: "config", details: [{ name: "target", original: "codex", revised: "claude-code" }] },
    ]);
  });

  it("uses reusable policy fields and linked profile instructions throughout the export", () => {
    expect(policyGuidance("autonomous", { tokenTarget: "800", verificationPolicy: "Run the editor test" }))
      .toContain("Target text token budget. 800");
    expect(policyGuidance("autonomous", { documentationPolicy: "Include the migration path" }))
      .toContain("Documentation deliverables. Include the migration path");
    expect(engineeringFiles(["codex", "claude-code"], "Keep the scope.", "Only edit the docs folder."))
      .toMatchObject({
        "codex/AGENTS.md": expect.stringContaining("Only edit the docs folder."),
        "claude-code/CLAUDE.md": expect.stringContaining("Only edit the docs folder."),
      });
  });

  it("orders dependencies, diagnoses cycles and exports node instructions", () => {
    const frontend = { ...newWorkflowNode("Frontend", 0), task: "Build the editor", output: "editor", path: "web" };
    const backend = { ...newWorkflowNode("Backend", 1), task: "Build the service", output: "service", path: "server" };
    const integration = { ...newWorkflowNode("Integration", 2), task: "Integrate", output: "report", dependsOn: [frontend.id, backend.id],
      input: "{{artifact:" + frontend.id + "}}" };
    const nodes = [frontend, backend, integration];
    expect(orderedWorkflow(nodes).groups.map((group) => group.length)).toEqual([2, 1]);
    expect(orderedWorkflow([{ ...frontend, dependsOn: [integration.id] }, backend, integration]).problems.some((item) =>
      item.code === "workflowCycle")).toBe(true);
    const files = workflowFiles(newAsset("workflow", "Delivery", { nodes }));
    expect(files["nodes/2-1.md"]).toContain("Frontend, Backend");
    expect(files["nodes/2-1.md"]).toContain("- Frontend: editor");
    expect(files["nodes/2-1.md"]).toContain("Frontend – editor");
    expect(files["HANDOFF.md"]).toContain("Deliverables");
    expect(files["WORKSPACES.md"]).toContain("## Frontend");
    expect(orderedWorkflow([frontend, backend, { ...integration, dependsOn: [backend.id] }]).problems
      .some((problem) => problem.code === "workflowReference")).toBe(true);
    expect(JSON.parse(files["workflow.json"]).order).toEqual([[frontend.id, backend.id], [integration.id]]);
  });

  it("validates skills and deterministic checks on real exported data", () => {
    const files = skillFiles("editor-verify", "Verify editor behavior", "Run the focused tests.", [{ name: "fixture.md", content: "# input" }]);
    const unzip = unzipSync(new Uint8Array(buildZip(files)));
    expect(strFromU8(unzip["editor-verify/SKILL.md"])).toContain("name: editor-verify");
    expect(strFromU8(unzip["editor-verify/references/fixture.md"])).toBe("# input");
    const binary = Uint8Array.of(65, 0, 255, 66);
    const assets = packSkillResources("editor-verify", files, [{ name: "sample.bin", bytes: binary }]);
    expect(unzipSync(new Uint8Array(buildZip(assets)))["editor-verify/assets/sample.bin"]).toEqual(binary);
    expect(skillFiles("pure", "Description", "Instructions", [
      { directory: "scripts", name: "verify.py", content: "print('fixture')" },
    ])["pure/scripts/verify.py"]).toContain("fixture");
    expect(() => skillFiles("pure", "Description", "Instructions", [
      { name: "A.md", content: "" }, { name: "a.MD", content: "" },
    ])).toThrow("duplicate_resource");
    expect(() => skillFiles("unsafe", "description", "Content", [{ name: "../file", content: "x" }])).toThrow();
    expect(checkAssertions('{"done":true}', "json\nfield:done\nexcludes:failed").every((check) => check.pass)).toBe(true);
    const schema = 'schema:{"type":"object","required":["done"],"properties":{"done":{"type":"boolean"}}}';
    expect(checkAssertions('{"done":true}', schema)[0].pass).toBe(true);
    expect(checkAssertions('{"done":"true"}', schema)[0].pass).toBe(false);
    expect(engineeringPath("codex")).toBe("AGENTS.md");
    expect(engineeringFile("cursor", "Keep the checks.")).toMatchObject({
      path: ".cursor/rules/cleantext.mdc", text: expect.stringMatching(/^---\nalwaysApply: false\n---/),
    });
    expect(Object.keys(engineeringFiles(["claude-code", "codex", "../wrong"], "Keep scope."))).toEqual([
      "claude-code/CLAUDE.md", "codex/AGENTS.md", "generic-coding/instructions.md",
    ]);
    expect(adaptPrompt("claude-code", "Preserve scope.")).toContain("Preserve scope.");
    expect(templateCategories).toHaveLength(9);
    expect(new Set(officialTemplates.map((template) => template.id)).size).toBe(officialTemplates.length);
  });
});
