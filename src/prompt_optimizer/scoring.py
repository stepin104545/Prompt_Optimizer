from __future__ import annotations

import re


TOKEN_RE = re.compile(r"[a-z0-9']+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def token_f1(predicted: str, expected: str) -> float:
    predicted_tokens = tokenize(predicted)
    expected_tokens = tokenize(expected)
    if not predicted_tokens or not expected_tokens:
        return 0.0

    expected_counts: dict[str, int] = {}
    for token in expected_tokens:
        expected_counts[token] = expected_counts.get(token, 0) + 1

    overlap = 0
    for token in predicted_tokens:
        count = expected_counts.get(token, 0)
        if count:
            overlap += 1
            expected_counts[token] = count - 1

    if overlap == 0:
        return 0.0
    precision = overlap / len(predicted_tokens)
    recall = overlap / len(expected_tokens)
    return 2 * precision * recall / (precision + recall)


def exact_match(predicted: str, expected: str) -> float:
    return float(predicted.strip().lower() == expected.strip().lower())


def blended_score(predicted: str, expected: str) -> float:
    return 0.85 * token_f1(predicted, expected) + 0.15 * exact_match(predicted, expected)

