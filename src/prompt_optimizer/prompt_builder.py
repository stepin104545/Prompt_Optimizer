from __future__ import annotations

from typing import Any

from .dataset import GoldenExample
from .evaluator import CandidateResult


def render_context(context: dict[str, Any]) -> str:
    lines: list[str] = []
    for key, value in context.items():
        title = key.replace("_", " ").title()
        if isinstance(value, list):
            lines.append(f"{title}:")
            lines.extend(f"- {item}" for item in value)
        else:
            lines.append(f"{title}: {value}")
    return "\n".join(lines)


def build_candidate_prompts(base_prompt: str, use_case_context: dict[str, Any]) -> list[str]:
    context_block = render_context(use_case_context)

    candidates = [
        base_prompt.strip(),
        f"""{base_prompt.strip()}

Use-case context:
{context_block}""",
        f"""You are working on this use case:
{context_block}

Task prompt:
{base_prompt.strip()}

Follow the use-case context exactly. If required information is missing, ask only for the missing information. Do not invent facts.""",
        f"""Use the following context to answer consistently:
{context_block}

Write the best response for the input.

Rules:
- Match the required output format.
- Satisfy the quality rules.
- Avoid the listed failure modes.
- Do not make promises that are not supported by the input.

Starting instruction:
{base_prompt.strip()}""",
    ]

    seen: set[str] = set()
    unique_candidates: list[str] = []
    for candidate in candidates:
        if candidate not in seen:
            seen.add(candidate)
            unique_candidates.append(candidate)
    return unique_candidates


def build_improved_prompts(
    best_result: CandidateResult,
    examples: list[GoldenExample],
    use_case_context: dict[str, Any],
    iteration: int,
) -> list[str]:
    context_block = render_context(use_case_context)
    weak_examples = sorted(
        best_result.examples,
        key=lambda result: result.score,
    )[:3]
    expected_by_id = {example.id: example.expected_output for example in examples}

    feedback_lines = []
    for result in weak_examples:
        expected = expected_by_id[result.id]
        feedback_lines.append(
            "\n".join(
                [
                    f"- Example id: {result.id}",
                    f"  Input: {result.input}",
                    f"  Previous output: {result.actual_output}",
                    f"  Desired output: {expected}",
                    f"  Previous score: {result.score:.3f}",
                ]
            )
        )

    focused_feedback = "\n".join(feedback_lines)
    return [
        f"""{best_result.prompt.strip()}

Optimization pass {iteration}:
The previous version scored {best_result.average_score:.3f}. Improve it by correcting the lowest-scoring golden examples.

Golden dataset feedback:
{focused_feedback}

When a new input is similar to a golden example, match the desired behavior exactly. Keep the response concise and grounded in the provided input.""",
        f"""Use-case context:
{context_block}

Optimized instruction:
Write the response that best satisfies the golden dataset expectations. Use the feedback below as behavioral guidance, not as permission to invent facts.

Golden dataset feedback:
{focused_feedback}

Base prompt:
{best_result.prompt.strip()}""",
    ]
