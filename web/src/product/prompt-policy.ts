export const policyPresets = [
  "quick", "engineering", "autonomous", "concise", "critical", "academic", "research", "context", "multiAgent",
] as const;

export type PolicyPreset = typeof policyPresets[number];

export const policyFields = [
  "revisionIntensity", "detailLevel", "sourceRetention", "tokenTarget", "autonomyLevel",
  "engineeringLevel", "executionPolicy", "contextPolicy", "teamPolicy", "verificationPolicy",
  "documentationPolicy", "outputPolicy", "customPolicy",
] as const;

const rules: Record<PolicyPreset, string> = {
  quick: "Use the shortest workflow that meets the stated acceptance checks.",
  engineering: "Map requirements to implementation, tests, migration, and observable deliverables.",
  autonomous: "Make reversible implementation decisions independently. Keep authority within the explicitly allowed scope.",
  concise: "Remove repeated wording. Keep all material facts, authorizations, prohibitions, and checks.",
  critical: "Call out ambiguity, disagreement, unsupported assumptions, and missing evidence by location.",
  academic: "Keep technical terms, methods, limitations, reproducibility details and source provenance.",
  research: "Define research questions and source standards. Separate evidence, inference, and uncertainty.",
  context: "Prioritize required text and dependencies. Preserve context length limits and refer to reusable material.",
  multiAgent: "State each role's ownership, shared dependencies, integration checks, and handoff artifacts.",
};

export function policyGuidance(preset: string, settings: Record<string, string>): string {
  const rule = Object.hasOwn(rules, preset) ? rules[preset as PolicyPreset] : rules.engineering;
  const labels: Record<typeof policyFields[number], string> = {
    revisionIntensity: "Revision intensity",
    detailLevel: "Level of detail",
    sourceRetention: "Material and wording to preserve",
    tokenTarget: "Target text token budget",
    autonomyLevel: "Degree of autonomy within granted permissions",
    engineeringLevel: "Engineering and compatibility constraints",
    executionPolicy: "Execution sequence and tool efficiency",
    contextPolicy: "Context selection and organization",
    teamPolicy: "Specific execution or collaboration preferences",
    verificationPolicy: "Verification and acceptance evidence",
    documentationPolicy: "Documentation deliverables",
    outputPolicy: "Output language and format",
    customPolicy: "Other policy requirements consistent with project constraints",
  };
  const selected = policyFields.filter((field) => settings[field]?.trim())
    .map((field) => labels[field] + ". " + settings[field].trim());
  return [rule, ...selected].join("\n");
}
