from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .dataset import GoldenExample
from .model_runner import Runner
from .scoring import blended_score


@dataclass(frozen=True)
class ExampleResult:
    id: str
    score: float
    input: str
    expected_output: str
    actual_output: str


@dataclass(frozen=True)
class CandidateResult:
    prompt: str
    average_score: float
    examples: list[ExampleResult]
    iteration: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "prompt": self.prompt,
            "average_score": self.average_score,
            "iteration": self.iteration,
            "examples": [asdict(example) for example in self.examples],
        }


def evaluate_candidate(
    prompt: str,
    examples: list[GoldenExample],
    use_case_context: dict[str, Any],
    runner: Runner,
    iteration: int = 0,
) -> CandidateResult:
    results: list[ExampleResult] = []
    for example in examples:
        actual = runner.run(
            {
                "prompt": prompt,
                "input": example.input,
                "context": use_case_context,
                "example": {
                    "id": example.id,
                    "context": example.context,
                    "tags": example.tags,
                },
            }
        )
        score = blended_score(actual, example.expected_output)
        results.append(
            ExampleResult(
                id=example.id,
                score=score,
                input=example.input,
                expected_output=example.expected_output,
                actual_output=actual,
            )
        )
    average = sum(result.score for result in results) / len(results)
    return CandidateResult(
        prompt=prompt,
        average_score=average,
        examples=results,
        iteration=iteration,
    )
