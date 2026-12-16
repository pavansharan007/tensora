# Tensora Desktop — macOS and Linux preview bundles

Download the macOS and Linux preview bundles from the [v0.6.0 release](https://github.com/pavansharan007/tensora/releases/tag/v0.6.0). They do not include llama.cpp or model weights.

- macOS: unzip `Tensora-Desktop-<version>-macOS-<arch>.zip` and move `Tensora Desktop.app` into Applications. The app is not signed or notarized in this preview.
- Linux: extract `Tensora-Desktop-<version>-Linux-<arch>.tar.gz` and run `./install.sh`. This installs under `~/.local` for the current user. Run `~/.local/opt/tensora-desktop/Tensora Desktop`, or start it from the application menu. To remove it, run `./uninstall.sh` from the extracted package.

Install a llama.cpp build that provides `llama-server` and `llama-bench`, and select a local GGUF in Tensora. Linux hosts need EGL/OpenGL runtime libraries (`libegl1` and `libgl1` on Ubuntu/Debian); other distributions provide equivalent packages. Calibration profiles, preferences and model files are stored outside the application bundle.
