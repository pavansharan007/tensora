# Changelog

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
