# Tensora

A local GGUF runtime manager for llama.cpp. Inspect models, calibrate a small set
of configurations, and launch an OpenAI-compatible llama-server.

## Quick start

Install from a checkout of this repository, then point Tensora at a local GGUF.

```bash
python -m pip install .
tensora inspect model.gguf
tensora optimize model.gguf
tensora serve model.gguf
```

For adaptive decoding, add `--adaptive` and optionally `--draft small.gguf`.
Connect clients to `http://127.0.0.1:8080/v1`. Tensora requires a separately
installed llama.cpp build and local model files. No model weights are bundled.

## Requirements

Python 3.10+, `llama-server` and `llama-bench` from the same llama.cpp build.
Install the executables on PATH or pass `--server` and `--bench` to optimize.

```bash
python -m pip install -e .
tensora hardware
tensora inspect path/to/model.gguf
tensora devices
tensora optimize path/to/model.gguf
tensora plan path/to/model.gguf
tensora serve path/to/model.gguf
```

Open http://127.0.0.1:8080 or connect to http://127.0.0.1:8080/v1.
Use `TENSORA_SERVER` and `TENSORA_BENCH` to set executable paths.
The server binds to loopback by default. Avoid exposing it to untrusted networks.

## Calibration

```bash
tensora optimize path/to/model.gguf --threads 4,8 --tokens 32 --repetitions 2
tensora optimize path/to/model.gguf --no-gpu
tensora serve path/to/model.gguf --backend cpu --threads 8
```

The default candidates use up to three CPU thread counts and up to two detected
GPU devices with full layer offload. Each uses Flash Attention and measures
single-stream decode with llama-bench. Failed candidates are reported and skipped.
The highest mean tokens/sec wins. Short runs can be noisy. Calibration can take
several minutes and uses the model and available compute resources.

Profiles are stored under `~/.cache/tensora/profiles`. Set `TENSORA_HOME` or pass
`--profile-dir DIR` to override the root. Pass the same directory to optimize and
serve. Profiles match model path, size and modification time, host information,
server executable path and file stamp, and detected device names. This is a
lightweight identity check. Recalibrate after driver changes or changes to
llama.cpp libraries. Keep server and bench from the same build.

`plan` and `serve` use a matching profile automatically. Explicit `--backend` or
`--threads` overrides bypass the profile. Use `--no-profile` to bypass it too.
Calibration measures decode at zero initial context. Long prompts, concurrent
requests and end-to-end chat latency can favor different settings. Profiles
select the worker settings used by normal and adaptive serving.

## Adaptive serving (opt-in)

Use a recent llama.cpp build with speculative decoding support. These examples
use local files. Replace both paths with your own GGUFs.

```bash
tensora plan target.gguf --adaptive --draft small.gguf
tensora serve target.gguf --adaptive --draft small.gguf
tensora serve target.gguf --adaptive
```

Run one server at a time. The last example enables lookup without a draft.
Use model `tensora-local` at `http://127.0.0.1:8080/v1`. The loopback-only gateway
supports JSON and SSE chat completions. It has no authentication. Send the full
conversation with each request. Use `/adaptive/status` to inspect metrics and
`X-Optimizer-Task` and `X-Optimizer-Mode` response headers for actual routing.

- English intent patterns route ordinary chat to normal decoding, generating
  code to a draft when supplied, and editing substantial supplied code to
  n-gram lookup. Classification can be wrong. No model family is hardcoded.
- Draft checks compare the GGUF tokenizer fields, including ordered token bytes.
  Padding IDs can differ in this single-slot setup. Matching metadata is a
  preliminary check only. Use a smaller compatible model. Unsupported worker
  launches fall back to normal decoding. A partial stream is never retried.
- The server runs one worker to limit memory. Changing mode reloads it and
  discards prompt cache. From a warm base worker, answers capped below 96
  tokens stay on base. For longer requests, once timing data exists, Tensora
  compares estimated decode savings with measured startup time. It uses
  256 tokens as the estimate without a positive limit. A first trial can be slower.
- Replies of at least 48 generated tokens update local statistics. Low acceptance
  (below 60% of at least 12 proposals), no proposals in 96 tokens, or speed
  below 97% of the baseline pauses speculation for three qualifying requests
  of that type. A baseline probe follows eight speculative samples. Adaptation
  happens between requests. The adaptive JSON next to calibration profiles
  stores timings and counts only. Stop the server and move that file to reset.
- Verified on Windows x64 with llama.cpp b13171 and a Qwen3.5 4B/0.8B pair.
  Other architectures and platforms need live validation.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Optional live server test with a local model:

```powershell
$env:TENSORA_TEST_MODEL = "D:\\models\\model.gguf"
python tests/smoke_server.py
```

Tensora reads GGUF v2/v3 metadata without loading weights. Model and backend
support depend on llama.cpp. Tensora does not download models.

For a live adaptive CPU smoke test, set both `TENSORA_TEST_MODEL` and
`TENSORA_TEST_DRAFT`, then run `python tests/smoke_adaptive.py`.


