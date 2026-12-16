<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./src/tensora/assets/logo-white.svg">
    <img src="./src/tensora/assets/logo-black.svg" alt="Tensora" width="112" height="112">
  </picture>
</div>

<h1 align="center">Tensora</h1>

<p align="center"><strong>Run local GGUF models with llama.cpp</strong></p>

Tensora checks your setup, measures settings on your hardware, and helps you
launch a local llama.cpp server. Use the command line or the desktop app.

## What you need

- A local `.gguf` model file. Tensora does not download models.
- A llama.cpp build for your operating system with both `llama-server` and
  `llama-bench` available. Use both executables from the same build.
- Python 3.10 or later for the CLI. The desktop bundles include their Python
  runtime.

Check that llama.cpp is available before opening Tensora:

```sh
llama-server --version
llama-bench --version
```

### Download llama.cpp

The commands below select the newest matching official release asset. They
fetch the CPU build; for GPU acceleration, choose a matching Vulkan, CUDA, or
other build from the [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases).

**Windows x64 (PowerShell):**

```powershell
$releases = Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=100"
$asset = $releases | ForEach-Object { $_.assets } | Where-Object { $_.name -match 'bin-win-cpu-x64\.zip$' } | Select-Object -First 1
if (-not $asset) { throw "No Windows x64 CPU build was found in the latest releases." }
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $asset.name
Expand-Archive -LiteralPath $asset.name -DestinationPath ".\llama.cpp" -Force
```

**macOS Apple Silicon or Linux x64 (curl):**

```sh
case "$(uname -s):$(uname -m)" in
  Darwin:arm64) asset_suffix="macos-arm64.tar.gz" ;;
  Linux:x86_64) asset_suffix="ubuntu-x64.tar.gz" ;;
  *) echo "No matching prebuilt CPU asset; see the llama.cpp releases page." >&2; exit 1 ;;
esac

asset_url="$(curl -fsSL 'https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=100' \
  | python3 -c 'import json,sys; suffix=sys.argv[1]; releases=json.load(sys.stdin); print(next(a["browser_download_url"] for r in releases for a in r.get("assets",[]) if a["name"].endswith(suffix)))' "$asset_suffix")"
curl -fL "$asset_url" -o llama.cpp.tar.gz
mkdir -p llama.cpp
tar -xzf llama.cpp.tar.gz -C llama.cpp
```

The archive may contain a subdirectory. Add the directory containing
`llama-server` and `llama-bench` to your `PATH`, then restart Tensora Desktop.
The latest official release page lists other platform and accelerator builds.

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
**Ctrl+C** in the terminal to stop the server.

`doctor` checks the model and llama.cpp setup. `optimize` measures a small set
of settings on your machine and saves the best result for that model. `serve`
uses the saved profile when available. To skip calibration, run `serve` directly.

## Option 2: Use Tensora Desktop

Download the build for your system from the
[Tensora v0.6.0 release](https://github.com/pavansharan007/tensora/releases/tag/v0.6.0):

| Platform | Download and install |
| --- | --- |
| Windows x64 | [Tensora Desktop v0.6.0 installer](https://github.com/pavansharan007/tensora/releases/download/v0.6.0/Tensora-Desktop-0.6.0-Windows-x64-Setup.exe). Run the installer and open Tensora Desktop from the Start menu. |
| macOS Apple Silicon (arm64) | [Tensora Desktop v0.6.0 ZIP](https://github.com/pavansharan007/tensora/releases/download/v0.6.0/Tensora-Desktop-0.6.0-macOS-arm64.zip). Extract the ZIP and move Tensora Desktop to Applications. |
| Linux x86_64 | [Tensora Desktop v0.6.0 tar.gz](https://github.com/pavansharan007/tensora/releases/download/v0.6.0/Tensora-Desktop-0.6.0-Linux-x86_64.tar.gz). Extract it, run `./install.sh`, then launch Tensora Desktop from your app menu. |

The desktop app walks you through choosing a GGUF, checking llama.cpp,
calibrating or benchmarking, and starting the local server. Use **Open browser**
to chat, and **Stop server** when finished.

The macOS preview is for Apple Silicon and is unsigned and not notarized. The
Linux preview targets x86_64 and may need GUI libraries supplied by your Linux
distribution. The Windows x64 installer is also provided as a release asset. All
desktop builds require separately installed llama.cpp and a local GGUF model;
they do not include model weights.

## License

MIT