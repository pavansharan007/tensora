# Tensora Desktop — macOS and Linux preview bundles

These native bundles are CI previews, not stable release installers. They do not include llama.cpp or model weights.

- macOS: unzip `Tensora-Desktop-<version>-macOS-<arch>.zip` and move `Tensora Desktop.app` into Applications. The app is not signed or notarized in this preview.
- Linux: extract `Tensora-Desktop-<version>-Linux-<arch>.tar.gz` and run `./install.sh`. This installs under `~/.local` for the current user. Run `~/.local/opt/tensora-desktop/Tensora Desktop`, or start it from the application menu. To remove it, run `./uninstall.sh` from the extracted package.

Install a llama.cpp build that provides `llama-server` and `llama-bench`, and select a local GGUF in Tensora. Linux desktop libraries required by the host distribution may also be needed. Calibration profiles, preferences and model files are stored outside the application bundle.
