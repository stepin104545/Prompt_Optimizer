from __future__ import annotations

import argparse
from pathlib import Path

from .dataset import load_context, load_dataset
from .gemma_server import GemmaServerConfig, build_server_command, default_model_path, run_server
from .model_runner import GemmaChatRunner, ModelRunner
from .optimizer import optimize, write_results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="prompt-optimizer")
    subparsers = parser.add_subparsers(dest="command_name", required=True)

    optimize_parser = subparsers.add_parser("optimize", help="optimize prompt candidates")
    optimize_parser.add_argument("--dataset", type=Path, required=True)
    optimize_parser.add_argument("--context", type=Path, required=True)
    optimize_parser.add_argument("--base-prompt", type=Path, required=True)
    optimize_parser.add_argument("--command", help="optional model command that reads JSON stdin and writes JSON stdout")
    optimize_parser.add_argument("--api-url", default="http://127.0.0.1:8000/v1/chat/completions")
    optimize_parser.add_argument("--model", default="gemma-4-local")
    optimize_parser.add_argument("--temperature", type=float, default=0.1)
    optimize_parser.add_argument("--max-tokens", type=int, default=300)
    optimize_parser.add_argument("--out", type=Path, default=Path("runs/latest"))
    optimize_parser.add_argument("--timeout-seconds", type=int, default=120)
    optimize_parser.add_argument("--target-score", type=float, default=0.95)
    optimize_parser.add_argument("--max-iterations", type=int, default=6)
    optimize_parser.add_argument("--limit-examples", type=int, help="optional smoke-test limit for dataset examples")

    serve_parser = subparsers.add_parser("serve-gemma", help="serve the local Gemma 4 GGUF model")
    serve_parser.add_argument("--model-path", type=Path)
    serve_parser.add_argument("--host", default="0.0.0.0")
    serve_parser.add_argument("--port", type=int, default=8000)
    serve_parser.add_argument("--llama-server-bin", default="llama-server")
    serve_parser.add_argument("--print-command", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command_name == "optimize":
        examples = load_dataset(args.dataset)
        if args.limit_examples is not None:
            examples = examples[: args.limit_examples]
        context = load_context(args.context)
        base_prompt = args.base_prompt.read_text(encoding="utf-8")
        if args.command:
            runner = ModelRunner(args.command, timeout_seconds=args.timeout_seconds)
        else:
            runner = GemmaChatRunner(
                api_url=args.api_url,
                model=args.model,
                timeout_seconds=args.timeout_seconds,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
            )
        results = optimize(
            base_prompt,
            examples,
            context,
            runner,
            target_score=args.target_score,
            max_iterations=args.max_iterations,
        )
        best = write_results(results, args.out, target_score=args.target_score)
        print(f"Best score: {best.average_score:.3f}")
        print(f"Target score: {args.target_score:.3f}")
        print(f"Target reached: {best.average_score >= args.target_score}")
        print(f"Iterations run: {max(result.iteration for result in results) + 1}")
        print(f"Best prompt: {args.out / 'best_prompt.md'}")
        print(f"Full results: {args.out / 'results.json'}")
        return 0 if best.average_score >= args.target_score else 1

    if args.command_name == "serve-gemma":
        project_root = Path(__file__).resolve().parents[2]
        config = GemmaServerConfig(
            model_path=args.model_path or default_model_path(project_root),
            host=args.host,
            port=args.port,
            llama_server_bin=args.llama_server_bin,
        )
        if args.print_command:
            print(" ".join(build_server_command(config)))
            return 0
        return run_server(config)

    parser.error(f"unknown command {args.command_name}")
    return 2
