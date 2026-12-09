"""Run the deterministic Prompt Studio quality suite."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cleantext_studio.intelligence.prompt_studio import (
    OptimizationLevel,
    PromptOptions,
    PromptScenario,
    PromptStudio,
    extract_protected_constraints,
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cases",
        type=Path,
        default=Path("evaluation/intelligence_cases.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(".tmp/intelligence-evaluation.json"),
    )
    return parser.parse_args()


def _options(scenario: str) -> PromptOptions:
    level = OptimizationLevel.DEEP if scenario in {"coding", "deep_research", "academic"} else OptimizationLevel.STANDARD
    return PromptOptions(
        scenario=PromptScenario(scenario),
        level=level,
        output_language="en",
        preserve_structure=True,
        markdown=True,
        acceptance_criteria=scenario in {"coding", "multi_agent"},
        task_breakdown=scenario in {"coding", "deep_research", "academic", "multi_agent"},
        optimize_tokens=scenario == "token_optimization",
        preserve_terms=True,
        preserve_paths=True,
        agent_autonomy=scenario in {"coding", "multi_agent"},
    )


def main() -> int:
    args = _parse_args()
    payload = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = payload.get("cases")
    if not isinstance(cases, list) or len(cases) < 150:
        raise SystemExit("The intelligence suite must contain at least 150 cases.")
    identifiers = [case.get("id") for case in cases if isinstance(case, dict)]
    if len(identifiers) != len(set(identifiers)):
        raise SystemExit("Evaluation case identifiers must be unique.")
    scenarios = {str(case.get("scenario")) for case in cases if isinstance(case, dict)}
    missing_scenarios = sorted(set(PromptScenario) - scenarios)
    if missing_scenarios:
        raise SystemExit(f"Missing Prompt Studio scenarios: {', '.join(missing_scenarios)}")

    engine = PromptStudio()
    results: list[dict[str, Any]] = []
    for case in cases:
        if not isinstance(case, dict):
            raise SystemExit("Every evaluation case must be an object.")
        source = str(case.get("input", ""))
        scenario = str(case.get("scenario", ""))
        constraints = extract_protected_constraints(source)
        result = engine.optimize(source, _options(scenario))
        source_ok = source in result.prompt
        constraints_ok = all(value in result.prompt for value in constraints)
        results.append(
            {
                "id": case.get("id"),
                "scenario": scenario,
                "source_verbatim": source_ok,
                "protected_constraints": constraints_ok,
                "constraint_count": len(constraints),
                "result_characters": len(result.prompt),
                "status": "PASS" if source_ok and constraints_ok else "PARTIAL",
            }
        )

    passed = sum(item["status"] == "PASS" for item in results)
    report = {
        "schema_version": 1,
        "run_at": datetime.now(UTC).isoformat(),
        "suite": str(args.cases),
        "case_count": len(results),
        "passed": passed,
        "failed_or_partial": len(results) - passed,
        "status": "PASS" if passed == len(results) else "PARTIAL",
        "scenarios": {scenario: sum(item["scenario"] == scenario for item in results) for scenario in sorted(scenarios)},
        "model_generation": "NOT_RUN: deterministic suite only",
        "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("case_count", "passed", "failed_or_partial", "status")}, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
