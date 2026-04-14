from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .dataset import GoldenExample
from .evaluator import CandidateResult, evaluate_candidate
from .model_runner import Runner
from .prompt_builder import build_candidate_prompts, build_improved_prompts


def optimize(
    base_prompt: str,
    examples: list[GoldenExample],
    use_case_context: dict[str, Any],
    runner: Runner,
    target_score: float = 0.95,
    max_iterations: int = 6,
) -> list[CandidateResult]:
    results: list[CandidateResult] = []
    seen_prompts: set[str] = set()
    candidates = build_candidate_prompts(base_prompt, use_case_context)

    for iteration in range(max_iterations + 1):
        current_results: list[CandidateResult] = []
        for candidate in candidates:
            if candidate in seen_prompts:
                continue
            seen_prompts.add(candidate)
            current_results.append(
                evaluate_candidate(
                    candidate,
                    examples,
                    use_case_context,
                    runner,
                    iteration=iteration,
                )
            )

        results.extend(current_results)
        if not results:
            break

        best = max(results, key=lambda result: result.average_score)
        if best.average_score >= target_score or iteration >= max_iterations:
            break

        candidates = build_improved_prompts(
            best,
            examples,
            use_case_context,
            iteration=iteration + 1,
        )

    return results


def write_results(
    results: list[CandidateResult],
    out_dir: Path,
    target_score: float = 0.95,
) -> CandidateResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    ranked = sorted(results, key=lambda result: result.average_score, reverse=True)
    best = ranked[0]

    (out_dir / "results.json").write_text(
        json.dumps(
            {
                "best_score": best.average_score,
                "target_score": target_score,
                "target_reached": best.average_score >= target_score,
                "candidate_count": len(ranked),
                "iterations_run": max(result.iteration for result in ranked) + 1,
                "results": [result.to_dict() for result in ranked],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (out_dir / "best_prompt.md").write_text(best.prompt + "\n", encoding="utf-8")
    return best
