import catalog from "./prompt-templates.json";
import locales from "./prompt-template-locales.json";
import { newAsset } from "./studio-domain";

export const officialTemplates = catalog.templates;
export const templateCategories = [...new Set(officialTemplates.map((template) => template.category))];
type Template = typeof officialTemplates[number];

export function templateText(template: Template, language: string) {
  const locale = (locales as Record<string, { templates: Record<string, { name: string; body: string }> }>)[language];
  return locale?.templates[template.id] ?? (language.startsWith("zh")
    ? { name: template.zhName, body: template.zhBody } : { name: template.name, body: template.body });
}

export function fromTemplate(template: Template, language: string, title: string, objective: string) {
  const locale = (locales as Record<string, { sections: string[] }>)[language];
  const scenarios = templateText(template, language);
  // Keep canonical section titles for source parsed from an English-only template.
  const hasTranslation = scenarios.body !== template.body || language === "en_US";
  const [objectiveTitle, workflowTitle, requirementsTitle, acceptanceTitle] = hasTranslation && locale
    ? locale.sections : ["Objective", "Workflow", "Requirements", "Acceptance Criteria"];
  const requested = objective.trim();
  const draft = newAsset("prompt", title.trim() || scenarios.name, {
    target: template.target,
    sections: [
      { id: crypto.randomUUID(), title: objectiveTitle, kind: "Objective", body: requested || "{{objective}}", active: true, required: true },
      { id: crypto.randomUUID(), title: workflowTitle, kind: "Workflow", body: scenarios.body, active: true },
      { id: crypto.randomUUID(), title: requirementsTitle, kind: "Requirements", body: "{{requirements}}", active: true },
      { id: crypto.randomUUID(), title: acceptanceTitle, kind: "Acceptance Criteria", body: "{{acceptance}}", active: true },
    ],
    variables: [
      ...(!requested ? [{ name: "objective", label: "", type: "multiline" as const, required: true, initial: "", choices: "", help: "" }] : []),
      { name: "requirements", label: "", type: "multiline", required: false, initial: "", choices: "", help: "" },
      { name: "acceptance", label: "", type: "multiline", required: false, initial: "", choices: "", help: "" },
    ],
  });
  return { ...draft, tags: template.tags };
}
