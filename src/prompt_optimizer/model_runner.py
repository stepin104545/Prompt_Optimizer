from __future__ import annotations

import json
import subprocess
from typing import Any, Protocol
from urllib.request import Request, urlopen


class Runner(Protocol):
    def run(self, payload: dict[str, Any]) -> str:
        ...


class ModelRunner:
    def __init__(self, command: str, timeout_seconds: int = 45) -> None:
        self.command = command
        self.timeout_seconds = timeout_seconds

    def run(self, payload: dict[str, Any]) -> str:
        process = subprocess.run(
            self.command,
            input=json.dumps(payload),
            capture_output=True,
            shell=True,
            text=True,
            timeout=self.timeout_seconds,
            check=False,
        )
        if process.returncode != 0:
            raise RuntimeError(
                f"model command failed with exit code {process.returncode}: {process.stderr.strip()}"
            )
        try:
            parsed = json.loads(process.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"model command did not return JSON: {process.stdout!r}") from exc
        if "output" not in parsed:
            raise RuntimeError("model command JSON must include an 'output' field")
        return str(parsed["output"])


class GemmaChatRunner:
    def __init__(
        self,
        api_url: str = "http://127.0.0.1:8000/v1/chat/completions",
        model: str = "gemma-4-local",
        timeout_seconds: int = 120,
        temperature: float = 0.1,
        max_tokens: int = 300,
    ) -> None:
        self.api_url = api_url
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.temperature = temperature
        self.max_tokens = max_tokens

    def run(self, payload: dict[str, Any]) -> str:
        request_payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": payload["prompt"],
                },
                {
                    "role": "user",
                    "content": self._build_user_message(payload),
                },
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        request = Request(
            self.api_url,
            data=json.dumps(request_payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=self.timeout_seconds) as response:
            raw = json.loads(response.read().decode("utf-8"))

        choices = raw.get("choices", [])
        if not choices:
            raise RuntimeError(f"Gemma API response did not include choices: {raw!r}")
        message = choices[0].get("message", {})
        output = str(message.get("content", "")).strip()
        if not output:
            raise RuntimeError("Gemma API returned an empty response")
        return output

    def _build_user_message(self, payload: dict[str, Any]) -> str:
        example = payload.get("example", {})
        lines = [
            f"Example id: {example.get('id', '')}",
            "Use-case context:",
            json.dumps(payload.get("context", {}), indent=2),
            "Input:",
            str(payload["input"]),
            "Output:",
        ]
        return "\n".join(lines)
