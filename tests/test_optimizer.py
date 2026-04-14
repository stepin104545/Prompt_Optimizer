from prompt_optimizer.dataset import GoldenExample
from prompt_optimizer.optimizer import optimize


class PromptSensitiveRunner:
    def run(self, payload: dict) -> str:
        if "Golden dataset feedback:" in payload["prompt"]:
            return "ask billing team to review"
        return "wrong answer"


def test_optimize_iterates_until_target_score() -> None:
    examples = [
        GoldenExample(
            id="case-001",
            input="billing issue",
            expected_output="ask billing team to review",
        )
    ]

    results = optimize(
        "Write a support response.",
        examples,
        {"use_case": "support"},
        PromptSensitiveRunner(),  # type: ignore[arg-type]
        target_score=0.95,
        max_iterations=3,
    )

    best = max(results, key=lambda result: result.average_score)
    assert best.average_score == 1.0
    assert best.iteration == 1
