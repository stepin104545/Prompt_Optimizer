from pathlib import Path

from prompt_optimizer.dataset import load_dataset


def test_load_dataset(tmp_path: Path) -> None:
    dataset = tmp_path / "golden.jsonl"
    dataset.write_text(
        '{"id":"one","input":"hello","expected_output":"hi","tags":["greeting"]}\n',
        encoding="utf-8",
    )

    examples = load_dataset(dataset)

    assert examples[0].id == "one"
    assert examples[0].tags == ["greeting"]
