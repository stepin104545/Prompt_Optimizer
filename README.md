# Prompt Optimizer

A small local framework for improving prompts against a golden dataset while keeping use-case context separate from the prompt text.

## What Goes Where

- `config/use_case.json`: product/use-case context, audience, output requirements, constraints, and evaluation notes.
- `prompts/base_prompt.md`: the starting prompt you want to improve.
- `data/golden_dataset.jsonl`: golden examples with inputs and expected outputs.
- `src/prompt_optimizer/`: optimizer, evaluator, dataset loader, and CLI.

## Quick Start

Put the Gemma 4 GGUF model in this project:

```bash
mkdir -p models
ln -s /Users/niranjankumarm/Documents/LLMOps/models/google_gemma-4-E4B-it-Q2_K_L.gguf \
  models/google_gemma-4-E4B-it-Q2_K_L.gguf
```

Start the local Gemma 4 API from this codebase:

```bash
PYTHONPATH=src python3 -m prompt_optimizer serve-gemma
```

Or use the wrapper script:

```bash
bin/run_gemma.sh
```

Check the local deployment:

```bash
bin/test_gemma.sh
```

Then run the optimizer:

```bash
bin/optimize_with_gemma.sh
```

Or install it locally first:

```bash
python3 -m pip install -e .
prompt-optimizer optimize \
  --dataset data/golden_dataset.jsonl \
  --context config/use_case.json \
  --base-prompt prompts/base_prompt.md \
  --target-score 0.95 \
  --max-iterations 6 \
  --out runs/latest
```

The command exits with status `0` only when the best candidate reaches the target score. If it cannot reach the target within `--max-iterations`, it still writes the best prompt and full results, then exits with status `1`.

The command evaluates candidate prompts against the golden dataset and writes:

- `runs/latest/results.json`
- `runs/latest/best_prompt.md`

## Golden Dataset Format

Each line in `data/golden_dataset.jsonl` is one JSON object:

```json
{"id":"case-001","input":"Customer says: I was charged twice","expected_output":"Acknowledge the billing issue, ask for the transaction details, and offer to investigate."}
```

Optional fields:

- `context`: per-example facts that should be supplied alongside the main input.
- `tags`: list of tags such as `["billing", "support"]`.

## Gemma API Defaults

By default the optimizer calls the local LLMOps Gemma 4 API:

```text
http://127.0.0.1:8000/v1/chat/completions
```

Default model name:

```text
gemma-4-local
```

Override these with `--api-url` and `--model`.

The `serve-gemma` command uses:

```text
models/google_gemma-4-E4B-it-Q2_K_L.gguf
```

Override the model file with `--model-path`.

## Optional Model Command Contract

If you pass `--command`, the optimizer calls your command once per dataset item instead of the Gemma API. It sends JSON on stdin:

```json
{
  "prompt": "candidate prompt text",
  "input": "golden example input",
  "context": {"use_case": "..."},
  "example": {"id": "case-001"}
}
```

Your command should print JSON on stdout:

```json
{"output":"model response here"}
```

This keeps the optimizer independent of any one LLM provider.
