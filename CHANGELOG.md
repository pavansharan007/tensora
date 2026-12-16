# Changelog

## Unreleased

## 0.8.0

- Add Ollama as a second provider for local model discovery, connection, and repeated chat benchmarks.
- Keep GGUF inspection, calibration, profiles, and llama.cpp server management specific to the llama.cpp provider.

## 0.7.0

- Improve desktop benchmark summaries with clearer latency and throughput comparisons.
- Explain whether a saved calibration profile applies, why it does not, and which settings are active.

## 0.6.0

- Add native macOS Apple Silicon and Linux x86_64 Tensora Desktop preview bundles.
- Include Linux per-user installation and removal scripts, application menu integration, and license notices.
- Build and smoke-launch the desktop previews on native CI runners.

## 0.5.0

- Add independent prompt-processing threads to planning and serving.
- Add opt-in CPU prompt-thread calibration with first-content and total latency reports.
- Verify installed CLI handling of paths with spaces and exclude local project notes from distributions.

## 0.4.0

- Add `tensora doctor` to check llama.cpp, available devices, and GGUF metadata.
- Add `tensora benchmark` to compare default, calibrated, and adaptive serving.
- Choose adaptive workers using measured response overhead and reload costs.
- Keep short requests on the base worker while speculative performance is unknown.

## 0.3.0

- Add opt-in adaptive serving with local draft and n-gram speculation.
- Check draft tokenizer metadata and fall back to normal decoding.
- Account for worker startup cost and retain local performance statistics.
- Add cross-platform CI and Python distribution metadata.

## 0.2.0

- Add llama-bench calibration and saved hardware profiles.

## 0.1.0

- Add GGUF inspection, hardware discovery and llama-server integration.
