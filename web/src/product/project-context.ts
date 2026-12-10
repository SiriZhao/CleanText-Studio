import type { Section, StudioAsset } from "./studio-domain";

export const projectFields = [
  ["project_goal", "product.project.goal"],
  ["workspace_path", "product.workflow.path"],
  ["repository_url", "product.project.repository"],
  ["version", "product.project.version"],
  ["default_branch", "product.project.branch"],
  ["technology_stack", "product.project.stack"],
  ["directory_layout", "product.project.structure"],
  ["runtime_environment", "product.project.environment"],
  ["build_commands", "product.project.build"],
  ["test_commands", "product.project.tests"],
  ["engineering_rules", "product.project.engineering"],
  ["code_style", "product.project.style"],
  ["git_workflow", "product.project.git"],
  ["documentation_rules", "product.policy.documentationPolicy"],
  ["locale_rules", "product.project.localization"],
  ["preferred_tools", "product.workflow.tools"],
  ["restricted_paths", "product.workflow.forbidden"],
  ["permission_scope", "product.workflow.scope"],
  ["acceptance_criteria", "product.workflow.acceptance"],
  ["known_issues", "product.project.issues"],
] as const;

export function updateProjectField(project: StudioAsset, key: string, label: string, value: string): Partial<StudioAsset> {
  const id = "project:" + key;
  const position = project.sections.findIndex((section) => section.id === id);
  const sections = [...project.sections];
  const definition: Section = { id, title: label, body: value, active: true };
  if (position < 0 && value.trim()) sections.push(definition);
  else if (position >= 0) {
    if (value.trim()) sections[position] = { ...sections[position], ...definition, active: sections[position].active };
    else sections.splice(position, 1);
  }
  return { sections };
}

export function projectFieldValues(project: StudioAsset): Record<string, string> {
  const values = { ...project.values };
  for (const [key] of projectFields) {
    const field = project.sections.find((section) => section.id === "project:" + key);
    if (field?.active) values[key] = field.body;
  }
  return values;
}
