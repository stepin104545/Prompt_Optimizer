from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess


DEFAULT_MODEL_NAME = "google_gemma-4-E4B-it-Q2_K_L.gguf"


@dataclass(frozen=True)
class GemmaServerConfig:
    model_path: Path
    host: str = "0.0.0.0"
    port: int = 8000
    llama_server_bin: str = "llama-server"


def default_model_path(project_root: Path) -> Path:
    return project_root / "models" / DEFAULT_MODEL_NAME


def build_server_command(config: GemmaServerConfig) -> list[str]:
    return [
        config.llama_server_bin,
        "--host",
        config.host,
        "--port",
        str(config.port),
        "-m",
        str(config.model_path),
    ]


def run_server(config: GemmaServerConfig) -> int:
    if not config.model_path.exists():
        raise FileNotFoundError(
            f"Gemma model not found at {config.model_path}. "
            "Place the GGUF file there or pass --model-path."
        )
    return subprocess.run(build_server_command(config), check=False).returncode
