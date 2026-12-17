import { useMemo, useRef, useState } from "react";
import { invoke } from "@tauri-apps/api/core";
import { ChevronDown, ChevronUp, CopyPlus, EyeOff, GripVertical, SlidersHorizontal, Trash2 } from "lucide-react";
import type { PlatformAdapter } from "../platform";
import { downloadFile, sensitiveText, type Translate } from "./persistence";
import { sourceText, newWorkflowNode, orderedWorkflow, type StudioAsset, type StudioStore, type GraphNode, type Section, type Variable, variableTypes } from "./studio-domain";
import { buildZip, engineeringFile, engineeringFiles, packSkillResources, skillDirectories, skillFiles, skillResourcePath, targetProfiles, workflowFiles,
  type SkillDirectory } from "./studio-export";

export function SectionEditor({ sections, change, optimize, saveTemplate, t }: {
  sections: Section[]; change: (value: Section[]) => void; optimize?: (section: Section) => void;
  saveTemplate: (section: Section) => void; t: Translate;
}) {
  const [dragged, setDragged] = useState("");
  const [options, setOptions] = useState("");
  const [closed, setClosed] = useState<Record<string, boolean>>({});
  const update = (id: string, patch: Partial<Section>) => change(sections.map((section) => section.id === id ? { ...section, ...patch } : section));
  const move = (from: string, to: string) => {
    if (from === to) return;
    const list = [...sections];
    const first = list.findIndex((item) => item.id === from);
    const second = list.findIndex((item) => item.id === to);
    if (first < 0 || second < 0) return;
    list.splice(second, 0, ...list.splice(first, 1));
    change(list);
  };
  return <div className="prompt-sections">
    {sections.map((section, index) => <section className="prompt-block" data-active={section.active} key={section.id} onDragOver={(event) => event.preventDefault()}
      onDrop={(event) => { event.preventDefault(); move(dragged, section.id); }}>
      <header className="prompt-section-bar">
        <button type="button" className="quiet-button prompt-grip" draggable onDragStart={() => setDragged(section.id)} onDragEnd={() => setDragged("")}
          title={section.title || t("product.prompt.section")} aria-label={section.title || t("product.prompt.section")}
          aria-expanded={!closed[section.id]} onClick={() => setClosed((items) => ({ ...items, [section.id]: !items[section.id] }))}>
          <GripVertical size={15} aria-hidden="true" />
          <ChevronDown size={13} aria-hidden="true" />
        </button>
        <input aria-label={t("product.prompt.section")} value={section.title} onChange={(event) => update(section.id, { title: event.target.value })} />
        {!section.active && <EyeOff size={15} className="product-meta" />}
        <button type="button" className="quiet-button" aria-expanded={options === section.id}
          title={t("product.prompt.options")} aria-label={t("product.prompt.options") + " · " + section.title}
          onClick={() => setOptions(options === section.id ? "" : section.id)}><SlidersHorizontal size={16} /></button>
      </header>
      {options === section.id && <div className="prompt-section-options">
        <div className="product-actions">
          <button type="button" className="prompt-section-icon" disabled={index === 0} title={t("product.prompt.moveUp")}
            aria-label={t("product.prompt.moveUp")} onClick={() => move(section.id, sections[index - 1].id)}><ChevronUp size={16} aria-hidden="true" /></button>
          <button type="button" className="prompt-section-icon" disabled={index === sections.length - 1} title={t("product.prompt.moveDown")}
            aria-label={t("product.prompt.moveDown")} onClick={() => move(section.id, sections[index + 1].id)}><ChevronDown size={16} aria-hidden="true" /></button>
          <button type="button" className="prompt-section-icon" title={t("product.prompt.duplicate")} aria-label={t("product.prompt.duplicate")}
            onClick={() => change([...sections, { ...section, id: crypto.randomUUID() }])}><CopyPlus size={15} aria-hidden="true" /></button>
          <button type="button" className="prompt-section-icon" title={t("product.prompt.remove")} aria-label={t("product.prompt.remove")}
            onClick={() => change(sections.filter((item) => item.id !== section.id))}><Trash2 size={15} aria-hidden="true" /></button>
        </div>

          <label><input type="checkbox" checked={section.active} onChange={(event) => update(section.id, { active: event.target.checked })} />{t("product.prompt.enabled")}</label>
          <label><input type="checkbox" checked={!!section.required} onChange={(event) => update(section.id, { required: event.target.checked })} />{t("product.prompt.required")}</label>
          <button type="button" className="prompt-section-action" disabled={!optimize || !section.body.trim()}
            aria-label={t("product.op.optimize") + " " + section.title} onClick={() => optimize?.(section)}>{t("product.op.optimize")}</button>
          <button type="button" className="prompt-section-action" disabled={!section.body.trim()}
            aria-label={t("product.prompt.saveTemplate") + " " + section.title}
            onClick={() => saveTemplate(section)}>{t("product.prompt.saveTemplate")}</button>
      </div>}
      {!closed[section.id] && <textarea dir="auto" aria-label={section.title} rows={2} value={section.body}
        onChange={(event) => update(section.id, { body: event.target.value })} />}
    </section>)}
  </div>;
}

export function VariablesEditor({ variables, values, change, bind, t }: {
  variables: Variable[]; values: Record<string, string>; change: (value: Variable[]) => void;
  bind: (name: string, value: string) => void; t: Translate;
}) {
  const edit = (index: number, value: Partial<Variable>) => change(variables.map((item, pos) => pos === index ? { ...item, ...value } : item));
  return <div className="product-fields">
    <button type="button" onClick={() => change([...variables, { name: "", label: "", type: "text", required: false, initial: "", choices: "", help: "" }])}>{t("product.prompt.addVariable")}</button>
    {variables.map((variable, index) => {
      const choices = variable.choices.split(/\r?\n/).filter(Boolean);
      const value = values[variable.name] ?? variable.initial;
      const label = variable.label || variable.name || t("product.prompt.value");
      return <details key={index} open={index === variables.length - 1 ? true : undefined}>
        <summary>{label} · {t("product.var." + variable.type)}</summary>
        <div className="product-fields">
          <label>{t("product.prompt.name")}<input value={variable.name} onChange={(event) => edit(index, { name: event.target.value })} /></label>
          <label>{t("product.prompt.label")}<input value={variable.label} onChange={(event) => edit(index, { label: event.target.value })} /></label>
          <label>{t("product.prompt.type")}<select value={variable.type} onChange={(event) => edit(index, { type: event.target.value as Variable["type"] })}>{variableTypes.map((type) =>
            <option value={type} key={type}>{t("product.var." + type)}</option>)}</select></label>
          <label><input type="checkbox" checked={variable.required} onChange={(event) => edit(index, { required: event.target.checked })} />{t("product.prompt.required")}</label>
          <label>{t("product.editor.default")}<input value={variable.initial} onChange={(event) => edit(index, { initial: event.target.value })} /></label>
          {["choice", "choices"].includes(variable.type) && <label>{t("product.prompt.choices")}<textarea value={variable.choices} onChange={(event) => edit(index, { choices: event.target.value })} /></label>}
          <label>{t("product.prompt.help")}<input value={variable.help} onChange={(event) => edit(index, { help: event.target.value })} /></label>
          <label>{t("product.prompt.validation")}<input value={variable.pattern ?? ""} onChange={(event) => edit(index, { pattern: event.target.value })} /></label>
          <label>{label}{variable.type === "boolean" || variable.type === "choice" ?
            <select value={value} onChange={(event) => bind(variable.name, event.target.value)}><option value="" />
              {(variable.type === "boolean" ? ["true", "false"] : choices).map((item) => <option key={item}>{item}</option>)}</select> :
            variable.type === "choices" ? <select multiple value={value.split(",").filter(Boolean)} onChange={(event) =>
              bind(variable.name, Array.from(event.target.selectedOptions, ({ value: item }) => item).join(","))}>{choices.map((item) => <option key={item}>{item}</option>)}</select> :
            ["multiline", "markdown", "code", "list"].includes(variable.type) ?
              <textarea value={value} onChange={(event) => bind(variable.name, event.target.value)} /> :
              <input type={variable.type === "number" ? "number" : variable.type === "date" ? "date" : "text"} value={value}
                onChange={(event) => bind(variable.name, event.target.value)} />}</label>
          <button type="button" onClick={() => change(variables.filter((_, pos) => pos !== index))}>{t("product.prompt.remove")}</button>
        </div>
      </details>;
    })}
  </div>;
}

const graphFields = ["name", "role", "task", "context", "scope", "tools", "forbidden", "path", "input", "output", "checks", "handoff", "acceptance"] as const;
const workflowTemplates = [
  ["frontEnd", "backEnd", "integration", "review"], ["development", "review"], ["architecture", "implementation", "audit"],
  ["research", "verification"], ["testing", "fix", "verification"], ["lead", "worker", "review"],
  ["implementation", "implementation", "integration"], ["research", "analysis", "review"], ["lead", "development", "development", "integration"],
] as const;

export function WorkflowEditor({ asset, change, common, store, platform, t }: {
  asset: StudioAsset; change: (value: GraphNode[]) => void; common: string; store: StudioStore; platform: PlatformAdapter; t: Translate;
}) {
  const [active, setActive] = useState("");
  const [graph, showGraph] = useState(true);
  const [zoom, setZoom] = useState(100);
  const [preview, setPreview] = useState("");
  const [notice, setNotice] = useState("");
  const nodes = asset.nodes;
  const selected = nodes.find((item) => item.id === active) ?? nodes[0];
  const analysis = useMemo(() => orderedWorkflow(nodes), [nodes]);
  const templates = useMemo(() => store.assets.filter((item) => item.kind === "template"), [store.assets]);
  const positions = new Map(nodes.map((node) => [node.id, node]));
  const update = (id: string, patch: Partial<GraphNode>) => change(nodes.map((node) => node.id === id ? { ...node, ...patch } : node));

  function template(index: number) {
    const next = workflowTemplates[index].map((role, position) => {
      const name = t("product.workflow.role." + role);
      return { ...newWorkflowNode(name, position), role: name };
    });
    if ([0, 6, 7].includes(index)) {
      next[2].dependsOn = [next[0].id, next[1].id];
      if (next[3]) next[3].dependsOn = [next[2].id];
    } else if (index === 8) {
      next[1].dependsOn = [next[0].id]; next[2].dependsOn = [next[0].id];
      next[3].dependsOn = [next[1].id, next[2].id];
    }
    else for (let position = 1; position < next.length; position += 1) next[position].dependsOn = [next[position - 1].id];
    change([...nodes, ...next]);
    setActive(next[0].id);
  }

  return <section className="product-fields">
    <header className="product-actions">
      <button type="button" onClick={() => { const node = newWorkflowNode(t("product.workflow.node"), nodes.length); change([...nodes, node]); setActive(node.id); }}>{t("product.workflow.newNode")}</button>
      <select aria-label={t("product.prompt.templates")} value="" onChange={(event) => template(Number(event.target.value))}>
        <option value="" disabled>{t("product.prompt.templates")}</option>{workflowTemplates.map((roles, index) =>
          <option value={index} key={index}>{roles.map((role) => t("product.workflow.role." + role)).join(" / ")}</option>)}</select>
      <button type="button" onClick={() => showGraph(!graph)} aria-pressed={graph}>{t("product.workflow.graph")}</button>
      <label>{t("product.workflow.zoom")}<input type="range" min="50" max="150" value={zoom} onChange={(event) => setZoom(event.target.valueAsNumber)} /></label>
      <button type="button" disabled={!nodes.length} onClick={() => {
        try {
          const files = workflowFiles(asset, common, store);
          if (Object.values(files).some(sensitiveText)) { setNotice("product.problem.sensitive"); return; }
          downloadFile("workflow.zip", buildZip(files), "application/zip");
          setNotice("workspace.exported");
        } catch { setNotice("product.export.invalid"); }
      }}>{t("product.workflow.export")}</button>
    </header>
    {graph && <div className="workflow-map-scroll"><div className="workflow-map" style={{ width: 560 * zoom / 100, height: (Math.max(230, ...nodes.map((node) => node.y + 75))) * zoom / 100 }}>
      <svg aria-hidden="true" className="workflow-edges">
        {nodes.flatMap((node) => node.dependsOn.map((id) => positions.get(id)).filter((source) => source !== undefined).map((source) =>
          <line key={source.id + node.id} x1={(source.x + 55) * zoom / 100} y1={(source.y + 14) * zoom / 100}
            x2={(node.x + 55) * zoom / 100} y2={(node.y + 14) * zoom / 100} />))}
      </svg>
      {nodes.map((node) => <button type="button" className="workflow-node" key={node.id} style={{ left: node.x * zoom / 100, top: node.y * zoom / 100 }}
        onClick={() => setActive(node.id)} aria-pressed={selected?.id === node.id}
        onPointerDown={(event) => event.currentTarget.setPointerCapture(event.pointerId)}
        onPointerMove={(event) => {
          if (!event.currentTarget.hasPointerCapture(event.pointerId) || !event.buttons) return;
          update(node.id, { x: Math.max(0, Math.min(440, node.x + event.movementX * 100 / zoom)), y: Math.max(0, node.y + event.movementY * 100 / zoom) });
        }}>{node.name}</button>)}
    </div></div>}
    <div className="product-tabs">{nodes.map((node) => <button type="button" key={node.id} onClick={() => setActive(node.id)} aria-pressed={selected?.id === node.id}>{node.name}</button>)}</div>
    {selected && <>
      <div className="product-form-grid">
        {graphFields.map((field) => <label key={field}>{t("product.workflow." + field)}<input value={selected[field] ?? ""}
          onChange={(event) => update(selected.id, { [field]: event.target.value })} /></label>)}
        {(templates.length > 0 || selected.template) && <label>{t("product.kind.template")}<select value={selected.template ?? ""}
          onChange={(event) => update(selected.id, { template: event.target.value || undefined })}>
          <option value="" />{selected.template && !templates.some(({ id }) => id === selected.template) &&
            <option value={selected.template} disabled>{t("product.problem.reference")}</option>}
          {templates.map((item) => <option value={item.id} key={item.id}>{item.title}</option>)}
        </select></label>}
        <label>{t("product.prompt.target")}<select value={selected.platform} onChange={(event) => update(selected.id, { platform: event.target.value })}>{targetProfiles.map((profile) =>
          <option key={profile.id} value={profile.id}>{profile.name}</option>)}</select></label>
        <label>{t("product.workflow.dependencies")}<select multiple value={selected.dependsOn} onChange={(event) => update(selected.id,
          { dependsOn: Array.from(event.target.selectedOptions, (option) => option.value) })}>{nodes.filter((node) => node.id !== selected.id).map((node) =>
          <option key={node.id} value={node.id}>{node.name}</option>)}</select></label>
        {selected.dependsOn.length > 0 && <label>{t("product.workflow.upstream")}
          <select value="" onChange={(event) => {
            if (event.target.value) update(selected.id, { input: [selected.input, "{{artifact:" + event.target.value + "}}"].filter(Boolean).join("\n") });
          }}><option value="" />{selected.dependsOn.map((id) => positions.get(id)).filter((node) => node !== undefined)
            .map((node) => <option key={node.id} value={node.id} disabled={!node.output.trim()}>{node.name} · {node.output || t("product.workflow.output")}</option>)}
          </select>
        </label>}
      </div>
      <div className="product-actions"><button type="button" onClick={() => {
        try {
          const group = analysis.groups.findIndex((items) => items.some((node) => node.id === selected.id));
          if (group < 0) throw new Error("invalid_workflow");
          const position = analysis.groups[group].findIndex((node) => node.id === selected.id);
          setPreview(workflowFiles(asset, common, store)["nodes/" + (group + 1) + "-" + (position + 1) + ".md"]);
          setNotice("");
        } catch { setNotice("product.export.invalid"); }
      }}>{t("product.prompt.preview")}</button>
      {preview && <button type="button" onClick={() => {
        if (sensitiveText(preview)) { setNotice("product.problem.sensitive"); return; }
        void platform.writeClipboardText(preview).then(() => setNotice("status.copy_ok"), () => setNotice("clipboardFailed"));
      }}>{t("action.copy")}</button>}
      <button type="button" onClick={() => change(nodes.filter((node) => node.id !== selected.id).map((node) => ({ ...node, dependsOn: node.dependsOn.filter((id) => id !== selected.id) })))}>{t("product.prompt.remove")}</button></div>
      {preview && <pre className="product-preview">{preview}</pre>}
    </>}
    {analysis.groups.map((group, index) => <p key={index}>{index + 1}. {group.map((node) => node.name).join(" · ")}</p>)}
    {analysis.problems.map((problem, index) => <p key={index}>{t("product.problem." + problem.code)} {problem.subject}</p>)}
    {notice && <p role="status">{t(notice)}</p>}
  </section>;
}

export function ExportCenter({ asset, rendered, projectRules, platform, t }: {
  asset: StudioAsset; rendered: string; projectRules: string; platform: PlatformAdapter; t: Translate;
}) {
  const [tab, setTab] = useState("engineering");
  const [format, setFormat] = useState("md");
  const [skill, setSkill] = useState("project-workflow");
  const [description, setDescription] = useState("");
  const [notice, setNotice] = useState("");
  const [skillFormat, setSkillFormat] = useState("zip");
  const [resourceDirectories, setResourceDirectories] = useState<Record<string, SkillDirectory>>({});
  const [resources, setResources] = useState<{ name: string; bytes: Uint8Array }[]>([]);
  const resourceInput = useRef<HTMLInputElement>(null);
  const [includeRaw, setIncludeRaw] = useState(false);
  const [otherTargets, setOtherTargets] = useState<string[]>([]);
  const documentText = includeRaw ? sourceText(asset) : rendered;
  const engineering = engineeringFile(asset.target, documentText, projectRules);
  const alternatives = otherTargets.filter((id) => id !== asset.target);
  const engineeringPack = tab === "engineering" && alternatives.length
    ? engineeringFiles([asset.target, ...alternatives], documentText, projectRules) : undefined;
  const path = tab === "skill" ? skill + "/SKILL.md" : tab === "engineering" ? engineering.path : "instruction." + format;
  const included = asset.attachments.filter((part) => part.include);
  const skillResources = included.map((part) => ({
    name: part.name, content: part.original.slice(part.start, part.end), directory: resourceDirectories[part.id],
  }));
  let skillPack: Record<string, string> | undefined;
  let completeSkill: ReturnType<typeof packSkillResources> | undefined;
  if (tab === "skill") {
    try {
      skillPack = skillFiles(skill, description, documentText, skillResources);
      completeSkill = packSkillResources(skill, skillPack, resources);
    }
    catch { /* The form displays the validation state before export. */ }
  }
  const preview = tab === "engineering" ? engineering.text : tab === "skill" ? skillPack?.[path] ?? documentText : documentText;
  async function addResources(files: File[]) {
    try {
      if (files.some((file) => file.size > 2_000_000)) throw new Error("resource_limit");
      const additions = await Promise.all(files.map(async (file) => ({
        name: file.name, bytes: new Uint8Array(await file.arrayBuffer()),
      })));
      for (const item of additions) skillResourcePath(skill || "project-workflow", "assets", item.name);
      const merged = new Map([...resources, ...additions].map((item) => [item.name.toLowerCase(), item]));
      const next = [...merged.values()];
      if (next.length > 40 || next.reduce((total, item) => total + item.bytes.byteLength, 0) > 8_000_000) {
        throw new Error("resource_limit");
      }
      setResources(next);
      setNotice("");
    } catch (error) {
      setNotice(error instanceof Error && error.message === "resource_limit" ? "product.error.resource_limit" : "product.export.invalid");
    }
  }

  async function save() {
    if (sensitiveText(preview) || tab === "skill" && skillResources.some((resource) => sensitiveText(resource.content))) { setNotice("product.problem.sensitive"); return; }
    try {
      if (tab === "skill") {
        if (!skillPack || (!completeSkill && skillFormat !== "markdown")) throw new Error("invalid_skill");
        if (skillFormat === "markdown") downloadFile("SKILL.md", skillPack[path]);
        else if (skillFormat === "directory") {
          const files = Object.fromEntries(Object.entries(completeSkill ?? {}).map(([name, content]) => [
            name.slice(skill.length + 1), typeof content === "string" ? content : Array.from(content),
          ]));
          const saved = await invoke<boolean>("export_skill_directory", { name: skill, files, label: t("product.export.directory") });
          if (!saved) return;
        }
        else if (completeSkill) downloadFile(skill + ".zip", buildZip(completeSkill), "application/zip");
      } else if (engineeringPack) {
        downloadFile("project-instructions.zip", buildZip(engineeringPack), "application/zip");
      } else if (tab === "engineering" && path.includes("/")) {
        downloadFile("project-instructions.zip", buildZip({ [path]: preview }), "application/zip");
      } else if (format === "docx" && tab === "file") {
        if (!await platform.saveDocument(preview, "docx")) return;
      }
      else downloadFile(path, preview);
      setNotice("workspace.exported");
    } catch (error) { setNotice(error === "export_exists" ? "product.export.exists" : "product.export.invalid"); }
  }
  return <div className="product-fields">
    <div className="product-tabs">{["engineering", "skill", "file"].map((item) => <button type="button" key={item} aria-pressed={tab === item} onClick={() => setTab(item)}>{t("product.export." + item)}</button>)}</div>
    {tab === "skill" && <div className="product-form-grid">
      <label>{t("product.prompt.name")}<input value={skill} onChange={(event) => setSkill(event.target.value)} /></label>
      <label>{t("product.prompt.help")}<input value={description} onChange={(event) => setDescription(event.target.value)} /></label>
      <label>{t("workspace.export")}<select value={skillFormat} onChange={(event) => setSkillFormat(event.target.value)}>
        <option value="zip">ZIP</option><option value="markdown">SKILL.md</option>
        {platform.kind === "desktop" && <option value="directory">{t("product.export.directory")}</option>}</select></label>
    </div>}
    {tab === "file" && <select aria-label={t("workspace.export")} value={format} onChange={(event) => setFormat(event.target.value)}><option>md</option><option>txt</option><option>docx</option></select>}
    {tab === "engineering" && <label>{t("product.export.targets")}
      <select multiple value={alternatives} onChange={(event) => setOtherTargets(Array.from(event.target.selectedOptions, (option) => option.value))}>
        {targetProfiles.filter((target) => target.id !== asset.target).map((target) => <option value={target.id} key={target.id}>{target.name}</option>)}
      </select>
    </label>}
    <label className="product-checkbox"><input type="checkbox" checked={includeRaw} onChange={(event) => setIncludeRaw(event.target.checked)} />
      {t("product.export.raw")}</label>
    <code>{path}</code>
    {tab === "skill" && skillFormat !== "markdown" && <div className="product-actions">
      <button type="button" onClick={() => resourceInput.current?.click()}>{t("product.export.addResources")}</button>
      <input type="file" ref={resourceInput} hidden multiple onChange={(event) => {
        const files = Array.from(event.target.files ?? []);
        if (files.length) void addResources(files);
        event.target.value = "";
      }} />
      {resources.map(({ name }) => <button type="button" key={name}
        onClick={() => setResources((items) => items.filter((item) => item.name !== name))}>{t("product.prompt.remove")} · {name}</button>)}
    </div>}
    {tab === "skill" && skillFormat !== "markdown" && included.map(({ id, name }) => <label key={id}>{name}
      <select value={resourceDirectories[id] ?? "references"} onChange={(event) => {
        const directory = event.target.value as SkillDirectory;
        setResourceDirectories((previous) => ({ ...previous, [id]: directory }));
      }}>{skillDirectories.map((directory) => <option key={directory}>{directory}</option>)}</select>
    </label>)}
    {tab === "skill" && completeSkill && skillFormat !== "markdown" && <ul>{Object.keys(completeSkill).map((name) => <li key={name}><code>{name}</code></li>)}</ul>}
    <pre className="product-preview">{preview}</pre>
    {engineeringPack && Object.entries(engineeringPack).slice(1).map(([name, content]) => <details key={name}>
      <summary><code>{name}</code></summary><pre className="product-preview">{content}</pre>
    </details>)}
    <button type="button" disabled={tab === "skill" && (!skillPack || skillFormat !== "markdown" && !completeSkill)}
      onClick={() => void save()}>{t("workspace.export")}</button>
    {notice && <p role="status">{t(notice)}</p>}
  </div>;
}
