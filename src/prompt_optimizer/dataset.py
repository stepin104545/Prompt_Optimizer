from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class GoldenExample:
    id: str
    input: str
    expected_output: str
    context: dict[str, Any] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)


def load_dataset(path: Path) -> list[GoldenExample]:
    examples: list[GoldenExample] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            try:
                examples.append(
                    GoldenExample(
                        id=str(raw["id"]),
                        input=str(raw["input"]),
                        expected_output=str(raw["expected_output"]),
                        context=dict(raw.get("context") or {}),
                        tags=list(raw.get("tags") or []),
                    )
                )
            except KeyError as exc:
                raise ValueError(f"{path}:{line_number} is missing required field {exc}") from exc
    if not examples:
        raise ValueError(f"{path} did not contain any golden examples")
    return examples


def load_context(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)

