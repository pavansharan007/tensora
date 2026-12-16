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

## Windows desktop preview

The Windows x64 installer bundles Python and Qt and installs per user. Open
**Tensora Desktop** from the Start menu or select the optional desktop shortcut
during installation. Install llama.cpp separately (for example, with
`winget install --id ggml.llamacpp --exact`) and have a local GGUF available.

From a source checkout with Python and llama.cpp installed, run these once
in PowerShell. Use the same environment for both commands.

```powershell
python -m pip install ".[desktop]"
tensora-desktop
```

Choose a local GGUF and use **Check setup** to inspect the model header,
llama.cpp executables and compute devices. **Calibrate** measures generation
speed and saves the winning configuration in the same profile cache used by
the CLI. **Benchmark chat** compares default, calibrated (if available) and
adaptive settings using two 64-token requests per configuration. The result table shows median decode speed, time to first output and total time.
Calibration and benchmarking show progress as they run. Use **Cancel** to stop
either job. The app remembers your last model, context size and local port.

**Start server** uses a matching saved profile when available. The server binds
to the selected loopback port. Once it is ready, **Open browser** opens the
llama.cpp web interface. **Stop** or close Tensora to shut down its server.
Use `TENSORA_SERVER` and `TENSORA_BENCH` to point to custom executables.

This desktop preview targets Windows with llama.cpp. macOS and Linux validation
and support for Ollama and LM Studio are planned separately.

### Build the Windows installer

Use an x64 Windows Python 3.13 environment and install
[Inno Setup](https://jrsoftware.org/inno-setup/downloads). From the checkout,
create a dedicated build environment and pass the path to its Python and to
the Inno Setup compiler:

```powershell
py -3.13 -m venv .tensora-local\installer-env
$python = (Resolve-Path .tensora-local\installer-env\Scripts\python.exe).Path
& $python -m pip install ".[desktop]" "PySide6-Essentials==6.12.1" "PyInstaller==6.22.3"
.\packaging\windows\build.ps1 -Python $python -Iscc "C:\Path\To\ISCC.exe"
```

The script writes the unsigned installer and prints its SHA-256 hash. Build
outputs are under `.tensora-local/windows-installer`. Uninstall through
**Settings → Apps → Installed apps**. Models, calibration profiles and app
preferences stay on disk.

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

### Prompt-processing threads

Tune prompt processing independently of generation on CPU:

```bash
tensora optimize model.gguf --threads 8 --threads-batch "8,10" --context 8192
tensora serve model.gguf --backend cpu --threads 8 --threads-batch 10 --context 8192
```

This opt-in calibration runs a streamed edit prompt with Flash Attention on and
compares time to first generated content, total latency and decode speed.
It includes a baseline with the same count for both thread settings and reports
the fastest median first-content time. Check the sample spread and decode speed
before applying the result. It leaves saved decode profiles untouched. In
`plan` and `serve`, `--threads-batch` can also override prompt processing while
using the device and generation threads from a saved profile.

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
  discards its prompt cache. Tensora keeps the base worker for requests capped
  below 128 tokens while speculative performance is unknown. Longer requests
  can try a speculative worker.
- With measurements available, Tensora estimates response time for base and
  speculative decoding using the token limit, decode speed, observed response
  overhead, and the reload cost for each mode. It estimates 256 tokens when
  the client supplies no positive limit. The first trial can be slower.
- Replies of at least 48 generated tokens update local statistics. Low acceptance
  (below 60% of at least 12 proposals) or no proposals in 96 tokens pauses
  speculation for three qualifying requests of that type. A baseline probe
  follows eight speculative samples if a baseline for that workload is still
  missing. The adaptive JSON next to calibration profiles stores timings and
  counts only. Stop the server and move that file to reset.
- Verified on Windows x64 with llama.cpp b13171 and a Qwen3.5 4B/0.8B pair.
  Other architectures and platforms need live validation.

## Setup diagnostics and benchmarks

```powershell
tensora doctor model.gguf --server path/to/llama-server --bench path/to/llama-bench
tensora optimize model.gguf
tensora benchmark model.gguf --output benchmark.json
tensora benchmark model.gguf --draft small.gguf --workload code --tokens 128
```

Use the same server build and profile directory for calibration and benchmarking.
The benchmark runs one server at a time with the same model, context, prompts,
sampling settings and token limit. It compares llama.cpp defaults, Tensora's
saved calibration when available, and adaptive serving. Pass a compatible draft
model to exercise draft decoding. The adaptive run starts with a fresh policy
and records the route used for each request.

The JSON includes per-request and median decode speed, time to first generated
content and total request latency. Initial model startup is recorded separately.
Any adaptive model reload during a request is included in its latency.
Compare completion counts and finish reasons alongside latency. Prompt caching
is disabled, and the first request for each workload is included. Increase
repetitions for a more stable comparison. The report omits file paths,
prompt text and model outputs.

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


