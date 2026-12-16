<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./src/tensora/assets/logo-white.svg">
    <img src="./src/tensora/assets/logo-black.svg" alt="Tensora" width="112" height="112">
  </picture>
</div>

<h1 align="center">Tensora</h1>

<p align="center"><strong>Run local models with llama.cpp and Ollama</strong></p>

Tensora checks your local inference setup, measures performance, and helps you
run models with llama.cpp or connect to an existing Ollama service. Use the
command line or desktop app.

## What you need

- For llama.cpp: a local `.gguf` model and a llama.cpp build with `llama-server`
  and `llama-bench` from the same build. Tensora does not download GGUF files.
- For Ollama: Ollama installed and running, with a model already installed in
  Ollama. Tensora does not manage Ollama downloads or model storage.
- Python 3.10 or later for the CLI. Desktop bundles include their Python runtime.

### Download llama.cpp

Use the one-line installer for your operating system:

**Windows (PowerShell):**

```powershell
irm https://llama.app/install.ps1 | iex
```

**macOS and Linux:**

```sh
curl -LsSf https://llama.app/install.sh | sh
```

After installation, open a new terminal if needed, then confirm both
`llama-server` and `llama-bench` are available:

```sh
llama-server --version
llama-bench --version
```

For accelerator-specific builds, see the [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases).

## Option 1: Use the CLI

Install Tensora from PyPI:

```sh
python -m pip install --upgrade tensora-runtime
tensora --help
```

On systems where Python is named `python3`, use `python3 -m pip`. Replace
`path/to/model.gguf` with the path to your model:

```sh
tensora doctor "path/to/model.gguf"
tensora optimize "path/to/model.gguf"
tensora serve "path/to/model.gguf"
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080) to use the local chat
page. OpenAI-compatible clients can use `http://127.0.0.1:8080/v1`. Press
**Ctrl+C** in the terminal to stop the llama.cpp server.
`doctor` checks the GGUF and llama.cpp setup. `optimize` measures a small set of
settings on your machine and saves the best result for that model. `serve` uses
the saved profile when available. To skip calibration, run `serve` directly.

### Use an existing Ollama model

Install Ollama with its official one-line installer:

**macOS and Linux:**

```sh
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows (PowerShell):**

```powershell
irm https://ollama.com/install.ps1 | iex
```

For manual downloads and other platform options, see the [official Ollama
download page](https://ollama.com/download).

After installation, start Ollama and pull a model, for example:

```sh
ollama pull llama3.2
```

Tensora connects to Ollama's local service and uses models already installed
there; the daemon and model storage remain managed by Ollama.

```sh
tensora ollama doctor
tensora ollama models
tensora ollama benchmark llama3.2 --context 4096 --tokens 128 --repetitions 2
```

Use `--host http://127.0.0.1:11434` if Ollama listens on a different endpoint.
The benchmark reports Ollama's prompt/decode timing, first-output latency,
total time, and repeated-run spread. Calibration and llama.cpp launch settings
remain specific to the llama.cpp provider. Tensora currently works with models
already installed in Ollama. To import a GGUF into Ollama, use
[Ollama's import guide](https://docs.ollama.com/import).

## Option 2: Use Tensora Desktop

Download the build for your system from the
[Tensora v0.8.0 release](https://github.com/pavansharan007/tensora/releases/tag/v0.8.0):

| Platform | Download and install |
| --- | --- |
| Windows x64 | [Tensora Desktop v0.8.0 installer](https://github.com/pavansharan007/tensora/releases/download/v0.8.0/Tensora-Desktop-0.8.0-Windows-x64-Setup.exe). Run the installer and open Tensora Desktop from the Start menu. |
| macOS Apple Silicon (arm64) | [Tensora Desktop v0.8.0 ZIP](https://github.com/pavansharan007/tensora/releases/download/v0.8.0/Tensora-Desktop-0.8.0-macOS-arm64.zip). Extract the ZIP and move Tensora Desktop to Applications. |
| Linux x86_64 | [Tensora Desktop v0.8.0 tar.gz](https://github.com/pavansharan007/tensora/releases/download/v0.8.0/Tensora-Desktop-0.8.0-Linux-x86_64.tar.gz). Extract it, run `./install.sh`, then launch Tensora Desktop from your app menu. |

In the app, choose **llama.cpp** to select a GGUF, check setup, calibrate or
benchmark, and start a managed local server. Choose **Ollama** to refresh its
installed-model list, connect to the running service, and benchmark a selected
model. **Disconnect** only disconnects Tensora; Ollama continues running.

The macOS preview is for Apple Silicon and is unsigned and not notarized. The Linux preview targets x86_64 and
may need GUI libraries supplied by your distribution. Desktop builds do not
include model weights. The llama.cpp workflow needs llama.cpp and a local GGUF;
the Ollama workflow needs Ollama and an installed model.

## License

MIT
