<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./src/tensora/assets/logo-white.svg">
    <img src="./src/tensora/assets/logo-black.svg" alt="" width="128" height="128">
  </picture>
</div>

<h1 align="center">Tensora</h1>

<p align="center"><strong>Run local GGUF models with llama.cpp</strong></p>

Tensora checks your setup, measures settings on your hardware and starts a
local chat server.

| If you want to… | Install |
| --- | --- |
| Run Tensora from a terminal or script on Windows, macOS or Linux | [Tensora CLI from PyPI](#install-the-cli) |
| Choose a model and run it from a Windows app | [Tensora Desktop for Windows x64](#install-tensora-desktop-on-windows) |

## Before you start

Both editions use llama.cpp to run models. Install a recent build with
**llama-server** and **llama-bench** from the same version, and have a local
GGUF model file ready. Check that your llama.cpp build supports the model.

On Windows, you can install llama.cpp from PowerShell:

```powershell
winget install --id ggml.llamacpp --exact
```

Open a new PowerShell window afterward so it picks up your updated PATH.
On macOS and Linux, get a build for your platform from the
[llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases) and put
both executables on PATH.

## Install the CLI

Install Python 3.10 or later, then install
[tensora-runtime](https://pypi.org/project/tensora-runtime/) and check the
command is available:

```sh
python -m pip install --upgrade tensora-runtime
tensora --help
```

If your system uses the command `python3`, use that in the first line. If
`tensora` is unavailable on PATH, use `python -m tensora` in its place.

Replace `path/to/model.gguf` with the full path to your model:

```sh
tensora doctor "path/to/model.gguf"
tensora serve "path/to/model.gguf"
```

Open [the local chat page](http://127.0.0.1:8080). For an OpenAI-compatible
client, use `http://127.0.0.1:8080/v1` as the base URL. Press **Ctrl+C** in the
terminal to stop the server.

To find faster generation settings on your machine, stop the server, run
`tensora optimize "path/to/model.gguf"`, then start the server again.
Tensora uses matching saved settings automatically.

## Install Tensora Desktop on Windows

1. [Download the Windows x64 installer](https://github.com/pavansharan007/tensora/releases/download/v0.5.0/Tensora-Desktop-0.5.0-Windows-x64-Setup.exe)
   and run the EXE. The installer includes Python and Qt. It installs for your
   Windows account and offers an optional desktop shortcut.
2. Open **Tensora Desktop** from the Start menu. Click **Choose GGUF** and select
   your model file.
3. Click **Check setup**. If the check cannot find llama.cpp, verify that
   `llama-server --version` and `llama-bench --version` both work in a new
   PowerShell window. Sign out and back in if the Start menu still uses the old
   PATH.
4. Click **Start server**, then **Open browser** to chat. Click **Stop server**
   or close Tensora when you’re done.

**Calibrate** measures generation speed and saves the fastest tested
configuration for this model and machine. **Benchmark chat** compares
configurations and shows tokens per second, time to first output and total
response time.

The installer is an unsigned desktop preview from the merged desktop changes
in [PR #2](https://github.com/pavansharan007/tensora/pull/2). The
[v0.5.0 release assets](https://github.com/pavansharan007/tensora/releases/tag/v0.5.0)
include its SHA-256 checksum. To uninstall, open **Settings → Apps → Installed
apps**. Your models, calibration profiles and desktop preferences stay on disk.

### Run the desktop app from source

In a checkout of this repository with Python and llama.cpp installed:

```powershell
python -m pip install ".[desktop]"
tensora-desktop
```

### Build the Windows installer

Use x64 Python 3.13 and [Inno Setup](https://jrsoftware.org/inno-setup/downloads).
From the repository checkout:

```powershell
py -3.13 -m venv .tensora-local\installer-env
$python = (Resolve-Path .tensora-local\installer-env\Scripts\python.exe).Path
& $python -m pip install ".[desktop]" "PySide6-Essentials==6.12.1" "PyInstaller==6.22.3"
.\packaging\windows\build.ps1 -Python $python -Iscc "C:\Path\To\ISCC.exe"
```

The build prints the SHA-256 hash and writes the installer to
`.tensora-local/windows-installer`.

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

### macOS and Linux desktop preview

Native macOS and Linux bundles are built by the
[desktop preview workflow](https://github.com/pavansharan007/tensora/actions/workflows/desktop-preview.yml).
Download its `tensora-desktop-macos` or `tensora-desktop-linux` artifact from a
successful workflow run. These are unsigned preview bundles, not stable release
installers. macOS users can move the extracted app to Applications. Linux users
can extract the archive and run `./install.sh`; `./uninstall.sh` removes the
per-user app. Read [the preview notes](packaging/desktop/README.md) before use.

Both bundles still require a separately installed llama.cpp build and a local
GGUF model. They do not include model files. Linux hosts may need GUI libraries
provided by their distribution.
