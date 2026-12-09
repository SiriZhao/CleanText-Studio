from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum


class PromptScenario(StrEnum):
    GENERAL = "general"
    CODING = "coding"
    DEEP_RESEARCH = "deep_research"
    ACADEMIC = "academic"
    MULTI_AGENT = "multi_agent"
    IMAGE = "image"
    TOKEN_OPTIMIZATION = "token_optimization"
    CUSTOM = "custom"


class OptimizationLevel(StrEnum):
    LIGHT = "light"
    STANDARD = "standard"
    DEEP = "deep"


@dataclass(slots=True, frozen=True)
class PromptOptions:
    scenario: PromptScenario = PromptScenario.GENERAL
    level: OptimizationLevel = OptimizationLevel.STANDARD
    output_language: str = "auto"
    detail: int = 2
    preserve_structure: bool = True
    markdown: bool = True
    acceptance_criteria: bool = True
    task_breakdown: bool = True
    optimize_tokens: bool = False
    preserve_terms: bool = True
    preserve_paths: bool = True
    agent_autonomy: bool = False
    additional_requirements: str = ""

    def __post_init__(self) -> None:
        if not 1 <= self.detail <= 3:
            raise ValueError("detail must be between 1 and 3")
        if len(self.output_language) > 40:
            raise ValueError("output_language must be 40 characters or fewer")
        if len(self.additional_requirements) > 20_000:
            raise ValueError("additional_requirements is too long")


@dataclass(slots=True, frozen=True)
class PromptStudioResult:
    prompt: str
    protected_constraints: tuple[str, ...]
    original_characters: int
    result_characters: int
    original_token_estimate: int
    result_token_estimate: int
    token_estimate_method: str = "rough estimate: 1 token per 4 characters; tokenizer unknown"

    @property
    def compression_percent(self) -> float:
        if self.original_characters == 0:
            return 0.0
        return (1 - self.result_characters / self.original_characters) * 100


_PATH_PATTERNS = (
    re.compile(r"""(?<![\w])(?:[A-Za-z]:\\|\\\\)[^\r\n<>:"|?*;,]+"""),
    re.compile(r"""(?<![\w])(?:\.\.?/)?[\w.@+-]+(?:/[\w.@+-]+)+"""),
    re.compile(r"""(?<![\w])[\w.@+-]+\.(?:py|pyi|ts|tsx|js|jsx|json|ya?ml|toml|ini|md|rst|txt|docx?|pdf|csv|sql|rs|go|java|cs|cpp|h|html|css|sh|ps1|lock)(?![\w])""", re.I),
)
_VERSION_PATTERN = re.compile(
    r"(?<![\w])(?:v|version\s*)?\d+(?:\.\d+){1,3}(?:[-+][A-Za-z0-9.-]+)?",
    re.I,
)
_PARAMETER_PATTERN = re.compile(
    r"(?<![\w-])--[\w-]+(?:=[^\s,;]+)?"
    r"|(?<![\w])[A-Za-z_][\w.-]*(?:=|:\s*)"
    r"(?![A-Za-z]:\\|/|\.\.?/)[^\s,;]+",
)
_NUMBER_PATTERN = re.compile(
    r"(?<![\w.])\d+(?:\.\d+)?"
    r"(?:\s?(?:tokens?|ms|KiB|MiB|GiB|KB|MB|GB|TB|fps|px|s|m|h|%))?"
    r"(?![\w])",
    re.I,
)
_SCENARIO_DETAILS: dict[PromptScenario, tuple[str, ...]] = {
    PromptScenario.GENERAL: (
        "State the intended outcome, audience, relevant context, and constraints.",
        "Resolve ambiguity only when the source gives enough evidence; otherwise ask a focused question.",
        "Match the requested response format and preserve the user's original intent.",
    ),
    PromptScenario.CODING: (
        "Inspect the named workspace, current repository state, project instructions, and affected callers before editing.",
        "Preserve explicit paths, filenames, versions, interfaces, exclusions, and user changes.",
        "Implement the requested behavior in the existing architecture; keep changes reviewable and avoid unrelated rewrites.",
        "Run the relevant existing checks and report exact commands, outcomes, and unverified external gates.",
        "Summarize changed files, behavior, validation evidence, commit or branch state, and remaining blockers.",
    ),
    PromptScenario.DEEP_RESEARCH: (
        "Define the research question, scope, and information date before collecting evidence.",
        "Prefer primary and authoritative sources; compare independent sources for material claims.",
        "Separate verified facts, analysis, and uncertainty. Keep dated claims anchored to exact dates.",
        "Cite evidence close to each claim and explain gaps or conflicting evidence.",
    ),
    PromptScenario.ACADEMIC: (
        "State the research question, scope, concepts, and any hypotheses supplied by the user.",
        "Describe a reproducible method and distinguish observed data from interpretation.",
        "Never invent references, data, quotations, participants, or results.",
        "Explain limitations and use the requested citation style only when specified.",
    ),
    PromptScenario.MULTI_AGENT: (
        "Give each agent a bounded role, owned paths, inputs, outputs, and acceptance checks.",
        "Declare dependencies and identify which work can run concurrently.",
        "Define handoff format, shared-file ownership, conflict resolution, and a final independent audit.",
        "Keep one coordinator responsible for integrating evidence and reporting unresolved disagreements.",
    ),
    PromptScenario.IMAGE: (
        "Describe the subject, setting, composition, viewpoint, lens or framing, and focal hierarchy.",
        "Specify lighting, palette, materials, texture, mood, and the requested visual style.",
        "State aspect ratio and the elements that must remain or be avoided.",
        "Describe only details that support the requested image; avoid contradictory style terms.",
    ),
    PromptScenario.TOKEN_OPTIMIZATION: (
        "Remove repeated wording and combine requirements that express the same rule.",
        "Keep the user's objective, all explicit constraints, exact paths, values, exceptions, and deliverables.",
        "Do not trade away meaning for a lower token estimate. Mark the tokenizer assumption.",
    ),
    PromptScenario.CUSTOM: (
        "Follow the user's selected workflow structure and custom requirements.",
        "Keep the original request as the source of truth and make any inferred additions reviewable.",
    ),
}

_HEADINGS: dict[str, dict[str, str]] = {
    "en": {
        "task": "Task",
        "source": "Original request (source of truth)",
        "constraints": "Protected details detected",
        "instructions": "Execution instructions",
        "deliverable": "Deliverable",
        "suggestions": "Suggestions to review; these were not explicitly authorized",
        "language": "Output language",
        "format": "Output format",
        "extra": "Additional user requirements",
    },
    "zh": {
        "task": "任务",
        "source": "用户原始要求（唯一事实依据）",
        "constraints": "识别出的需保留信息",
        "instructions": "执行要求",
        "deliverable": "交付内容",
        "suggestions": "需审阅的补充建议（用户未明确授权）",
        "language": "输出语言",
        "format": "输出格式",
        "extra": "用户补充要求",
    },
    "ja": {
        "task": "タスク",
        "source": "元の依頼（唯一の基準）",
        "constraints": "保持すべき詳細",
        "instructions": "実行要件",
        "deliverable": "成果物",
        "suggestions": "確認が必要な提案（明示的な許可ではありません）",
        "language": "出力言語",
        "format": "出力形式",
        "extra": "追加要件",
    },
    "ko": {
        "task": "작업",
        "source": "원본 요청(기준)",
        "constraints": "보존해야 할 세부 정보",
        "instructions": "실행 요구사항",
        "deliverable": "산출물",
        "suggestions": "검토할 제안(명시적으로 승인되지 않음)",
        "language": "출력 언어",
        "format": "출력 형식",
        "extra": "추가 요구사항",
    },
    "es": {
        "task": "Tarea",
        "source": "Solicitud original (fuente de verdad)",
        "constraints": "Detalles que deben conservarse",
        "instructions": "Instrucciones de ejecución",
        "deliverable": "Entregable",
        "suggestions": "Sugerencias para revisar; no fueron autorizadas explícitamente",
        "language": "Idioma de salida",
        "format": "Formato de salida",
        "extra": "Requisitos adicionales",
    },
    "fr": {
        "task": "Tâche",
        "source": "Demande originale (référence)",
        "constraints": "Détails à préserver",
        "instructions": "Consignes d’exécution",
        "deliverable": "Livrable",
        "suggestions": "Suggestions à vérifier, non autorisées explicitement",
        "language": "Langue de sortie",
        "format": "Format de sortie",
        "extra": "Exigences supplémentaires",
    },
    "de": {
        "task": "Aufgabe",
        "source": "Ursprüngliche Anfrage (maßgeblich)",
        "constraints": "Zu erhaltende Details",
        "instructions": "Ausführungsanweisungen",
        "deliverable": "Ergebnis",
        "suggestions": "Zu prüfende Vorschläge; nicht ausdrücklich freigegeben",
        "language": "Ausgabesprache",
        "format": "Ausgabeformat",
        "extra": "Zusätzliche Anforderungen",
    },
    "pt": {
        "task": "Tarefa",
        "source": "Pedido original (referência)",
        "constraints": "Detalhes a preservar",
        "instructions": "Instruções de execução",
        "deliverable": "Entrega",
        "suggestions": "Sugestões para revisar; não foram autorizadas explicitamente",
        "language": "Idioma de saída",
        "format": "Formato de saída",
        "extra": "Requisitos adicionais",
    },
    "ru": {
        "task": "Задача",
        "source": "Исходный запрос (основа)",
        "constraints": "Детали, которые нужно сохранить",
        "instructions": "Инструкции по выполнению",
        "deliverable": "Результат",
        "suggestions": "Предложения для проверки; они не были явно разрешены",
        "language": "Язык ответа",
        "format": "Формат ответа",
        "extra": "Дополнительные требования",
    },
    "ar": {
        "task": "المهمة",
        "source": "الطلب الأصلي (المرجع الأساسي)",
        "constraints": "التفاصيل المطلوب الحفاظ عليها",
        "instructions": "تعليمات التنفيذ",
        "deliverable": "المخرجات",
        "suggestions": "اقتراحات للمراجعة؛ لم يُصرّح بها صراحةً",
        "language": "لغة الإخراج",
        "format": "تنسيق الإخراج",
        "extra": "متطلبات إضافية",
    },
    "hi": {
        "task": "कार्य",
        "source": "मूल अनुरोध (प्रामाणिक स्रोत)",
        "constraints": "सुरक्षित रखने योग्य विवरण",
        "instructions": "कार्यान्वयन निर्देश",
        "deliverable": "डिलिवरेबल",
        "suggestions": "समीक्षा हेतु सुझाव; स्पष्ट अनुमति नहीं मिली",
        "language": "आउटपुट भाषा",
        "format": "आउटपुट प्रारूप",
        "extra": "अतिरिक्त आवश्यकताएँ",
    },
}

_DELIVERABLES: dict[PromptScenario, str] = {
    PromptScenario.GENERAL: "A response that directly satisfies the original request.",
    PromptScenario.CODING: "Implemented changes, relevant test evidence, and a concise handoff.",
    PromptScenario.DEEP_RESEARCH: "An evidence-linked report with methods, findings, uncertainty, and sources.",
    PromptScenario.ACADEMIC: "A reproducible, source-grounded academic deliverable with limitations.",
    PromptScenario.MULTI_AGENT: "Integrated output, agent handoffs, conflict notes, and independent review.",
    PromptScenario.IMAGE: "One coherent image-generation prompt with visual and exclusion details.",
    PromptScenario.TOKEN_OPTIMIZATION: "A concise prompt plus a list of preserved constraints and an estimate method.",
    PromptScenario.CUSTOM: "The deliverable defined by the selected custom workflow.",
}


def _language_key(value: str) -> str:
    normalized = value.strip().replace("_", "-").lower()
    if normalized == "auto":
        return "en"
    if normalized.startswith(("zh", "cmn")):
        return "zh"
    if normalized.startswith("ja"):
        return "ja"
    if normalized.startswith("ko"):
        return "ko"
    if normalized.startswith("es"):
        return "es"
    if normalized.startswith("fr"):
        return "fr"
    if normalized.startswith("de"):
        return "de"
    if normalized.startswith("pt"):
        return "pt"
    if normalized.startswith("ru"):
        return "ru"
    if normalized.startswith("ar"):
        return "ar"
    if normalized.startswith("hi"):
        return "hi"
    return "en"


def _label(options: PromptOptions, key: str) -> str:
    return _HEADINGS[_language_key(options.output_language)][key]


def extract_protected_constraints(text: str) -> tuple[str, ...]:
    candidates: list[tuple[int, str]] = []
    for pattern in (*_PATH_PATTERNS, _VERSION_PATTERN, _PARAMETER_PATTERN, _NUMBER_PATTERN):
        candidates.extend((match.start(), match.group(0).strip()) for match in pattern.finditer(text))
    unique: list[str] = []
    for _, value in sorted(candidates, key=lambda item: item[0]):
        normalized = value.rstrip(".,;:)")
        if normalized and normalized not in unique:
            unique.append(normalized)
    return tuple(unique)


class PromptStudio:
    """Build an executable prompt while keeping source text and additions distinct."""

    def optimize(
        self, source: str, options: PromptOptions | None = None
    ) -> PromptStudioResult:
        options = options or PromptOptions()
        original = source
        if not original.strip():
            raise ValueError("Enter a prompt before optimizing it.")

        scenario = PromptScenario(options.scenario)
        labels = {key: _label(options, key) for key in _HEADINGS["en"]}
        language = (
            "the same language as the original request"
            if options.output_language.strip().lower() == "auto"
            else options.output_language.strip()
        )
        format_name = "Markdown" if options.markdown else "plain text"
        lines = [
            f"# {labels['task']}",
            f"Prepare and carry out the user's {scenario.value.replace('_', ' ')} task.",
            "",
            f"## {labels['source']}",
            "<original_request>",
            original,
            "</original_request>",
        ]

        protected = extract_protected_constraints(original) if options.preserve_paths else ()
        if options.preserve_terms and protected:
            lines.extend(
                [
                    "",
                    f"## {labels['constraints']}",
                    "Preserve these exact values where they appear in the source request:",
                    *[f"- `{item}`" for item in protected],
                ]
            )

        if options.level != OptimizationLevel.LIGHT:
            lines.extend(
                [
                    "",
                    f"## {labels['instructions']}",
                    *[f"- {item}" for item in _SCENARIO_DETAILS[scenario]],
                ]
            )
            if options.task_breakdown and scenario in {
                PromptScenario.CODING,
                PromptScenario.DEEP_RESEARCH,
                PromptScenario.ACADEMIC,
                PromptScenario.MULTI_AGENT,
            }:
                lines.append(
                    "- Break the work into ordered steps when that improves execution clarity."
                )
            if options.acceptance_criteria and scenario in {
                PromptScenario.CODING,
                PromptScenario.DEEP_RESEARCH,
                PromptScenario.ACADEMIC,
                PromptScenario.MULTI_AGENT,
            }:
                lines.append(
                    "- Include observable acceptance checks; label any added checks as suggestions."
                )
            if options.agent_autonomy:
                lines.append(
                    "- Make reasonable implementation decisions within the stated scope; preserve user data and stop at irreversible external actions."
                )

        lines.extend(
            [
                "",
                f"## {labels['deliverable']}",
                _DELIVERABLES[scenario],
                f"- Write the result in {language}.",
                f"- Use {format_name} with a clear hierarchy and no redundant restatement.",
            ]
        )
        if options.preserve_structure:
            lines.append("- Preserve useful structure from the original request.")
        if options.optimize_tokens or scenario == PromptScenario.TOKEN_OPTIMIZATION:
            lines.append(
                "- Remove repetition only when doing so cannot remove a constraint, exception, path, value, or deliverable."
            )
        if options.level == OptimizationLevel.DEEP:
            lines.extend(
                [
                    "",
                    f"## {labels['suggestions']}",
                    "- Put any inferred improvements here as optional recommendations. Do not present them as user-approved requirements.",
                ]
            )
        if options.additional_requirements.strip():
            lines.extend(
                [
                    "",
                    f"## {labels['extra']}",
                    options.additional_requirements.strip(),
                ]
            )

        prompt = "\n".join(lines).strip()
        return PromptStudioResult(
            prompt=prompt,
            protected_constraints=protected,
            original_characters=len(source),
            result_characters=len(prompt),
            original_token_estimate=max(1, (len(source) + 3) // 4),
            result_token_estimate=max(1, (len(prompt) + 3) // 4),
        )
