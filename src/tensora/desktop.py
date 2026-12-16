"""Tensora Desktop's Windows-first llama.cpp workflow."""
import socket
import sys

from . import benchmark, calibration, doctor
from .gguf import inspect_gguf
from .runtime import launch_plan


def main():
    try:
        from .desktop_window import run
    except ModuleNotFoundError as exc:
        if exc.name != "PySide6":
            raise
        message = 'Desktop support requires Qt. Install with python -m pip install "tensora-runtime[desktop]".'
        if sys.platform == "win32":
            from ctypes import windll

            windll.user32.MessageBoxW(None, message, "Tensora Desktop", 0x10)
        else:
            print(message, file=sys.stderr)
        return 1
    return run()


def check(model, progress):
    report = doctor.run(model)
    lines = []
    labels = {
        "gguf": "GGUF metadata", "llama_server": "llama-server",
        "llama_bench": "llama-bench", "devices": "Compute devices",
    }
    for key in ("gguf", "llama_server", "llama_bench", "devices"):
        if key not in report["checks"]:
            continue
        item = report["checks"][key]
        detail = item.get("error", "")
        if item["ok"]:
            value = item["result"]
            if key == "gguf":
                detail = f"{value['architecture']} / {value['size_bytes'] / 2**30:.2f} GiB"
            elif key == "devices":
                detail = ", ".join(device["name"] for device in value) or "CPU only"
            else:
                detail = next(
                    (line for line in value.splitlines() if line.startswith("version:")),
                    value.splitlines()[0] if value else "Detected",
                )
        lines.append(f"{labels[key]}  {'OK' if item['ok'] else 'Failed'}  ·  {detail}")
    status = "Setup checks passed" if report["ok"] else "Setup needs attention"
    return status, "\n".join(lines)


def calibrate(model, progress, cancellation):
    inspect_gguf(model)
    _, profile = calibration.optimize(model, progress=progress, cancellation=cancellation)
    lines = []
    for result in profile["results"]:
        config = result["config"]
        device = "CPU" if config["device"] == "none" else config["device"]
        lines.append(f"{device}  ·  {config['threads']} threads  ·  {result['mean_tps']:.2f} tokens/s")
    failed = len(profile["failures"])
    if failed:
        lines.append(f"Skipped {failed} candidate(s). See Activity for details.")
    return "Best measured configuration saved", "\n".join(lines)


def compare(model, context, progress, cancellation):
    inspect_gguf(model)
    report = benchmark.run(
        model, None, context, None, None, "chat", 64, 2, progress, cancellation=cancellation,
    )
    names = {
        "llama_cpp": "llama.cpp default",
        "tensora_calibrated": "Tensora calibrated",
        "tensora_adaptive": "Tensora adaptive",
    }
    rows = []
    for mode, result in report["results"].items():
        chat = result["workloads"]["chat"]
        speed = chat["median_decode_tps"]
        rows.append((
            names[mode], f"{speed:.2f}" if speed is not None else "Unavailable",
            f"{chat['median_ttft_s']:.2f}", f"{chat['median_total_s']:.2f}",
        ))
    return rows


def prepare_server(model, context, port, progress):
    plan = launch_plan(model, context=context, port=port, progress=progress)
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", port))
        except OSError as exc:
            raise ValueError(f"Port {port} is unavailable. Choose a different local port.") from exc
    return plan


if __name__ == "__main__":
    raise SystemExit(main())
