"""Bounded decode calibration and hardware-specific profiles."""
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from .hardware import detect
from . import llamacpp

SCHEMA = 1


def locate_bench(value=None):
    name = value or os.environ.get("TENSORA_BENCH") or "llama-bench"
    path = shutil.which(name)
    if not path:
        raise ValueError("llama-bench not found. Pass --bench PATH.")
    return path


def stamp(path):
    p = Path(path).resolve()
    s = p.stat()
    return {"path": str(p), "size": s.st_size, "mtime_ns": s.st_mtime_ns}


def gpu_devices(server):
    listing = llamacpp.devices(server)
    return [{"id": m.group(1), "name": re.split(r"\s+\(\d+ MiB", m.group(2))[0].strip()}
            for line in listing.splitlines()
            if (m := re.match(r"^\s*([A-Za-z][\w-]*\d+):\s*(.+)$", line))]


def identity(model, server):
    exe = llamacpp.locate_server(server)
    return {"schema": SCHEMA, "model": stamp(model), "host": detect(),
            "server": stamp(exe), "devices": gpu_devices(exe)}


def profile_path(identity, directory=None):
    root = Path(directory or os.environ.get("TENSORA_HOME") or Path.home() / ".cache" / "tensora")
    digest = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    return root / "profiles" / (digest + ".json")


def candidates(host, devices, threads=None, gpu=True):
    count = host.get("logical_cpus") or 1
    values = threads if threads is not None else sorted({min(count, n) for n in (4, 8, 12)})
    if not values or any(n < 1 or n > count for n in values):
        raise ValueError(f"Thread counts must be between 1 and {count}")
    configs = [{"device": "none", "gpu_layers": 0, "threads": n, "flash": "on"}
               for n in dict.fromkeys(values)]
    if gpu:
        configs.extend({"device": d["id"], "gpu_layers": 99, "threads": min(8, count), "flash": "on"}
                       for d in devices[:2])
    return configs


def measure(bench, model, config, tokens, repetitions, *, cancellation=None):
    args = [bench, "--offline", "-m", str(Path(model).resolve()), "-p", "0",
            "-n", str(tokens), "-r", str(repetitions), "-t", str(config["threads"]),
            "-dev", config["device"], "-ngl", str(config["gpu_layers"]),
            "-fa", config["flash"], "-o", "jsonl"]
    if cancellation is None:
        run = subprocess.run(args, capture_output=True, text=True, timeout=300,
                             creationflags=llamacpp.NO_CONSOLE)
    else:
        process = cancellation.start(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True, creationflags=llamacpp.NO_CONSOLE)
        try:
            with process:
                try:
                    stdout, stderr = process.communicate(timeout=300)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
                    raise
                cancellation.check()
                run = subprocess.CompletedProcess(args, process.returncode, stdout, stderr)
        finally:
            cancellation.release(process)
    if run.returncode:
        raise ValueError((run.stderr or run.stdout)[-1200:])
    rows = [json.loads(line) for line in run.stdout.splitlines() if line.strip()]
    if len(rows) != 1 or rows[0].get("n_gen") != tokens or rows[0].get("n_prompt") != 0:
        raise ValueError("Unexpected llama-bench result")
    row = rows[0]
    if row.get("n_threads") != config["threads"] or row.get("n_gpu_layers") != config["gpu_layers"]:
        raise ValueError("llama-bench changed requested settings")
    samples = row.get("samples_ts") or [row["avg_ts"]]
    if not all(isinstance(x, (float, int)) and 0 < x < 10000 for x in samples):
        raise ValueError("Invalid benchmark speed")
    return {"config": config, "samples_tps": samples, "mean_tps": sum(samples)/len(samples),
            "build_commit": row.get("build_commit")}


def optimize(model, server=None, bench=None, threads=None, gpu=True, tokens=32,
             repetitions=2, directory=None, progress=print, *, cancellation=None):
    if not 8 <= tokens <= 512 or not 1 <= repetitions <= 5:
        raise ValueError("Use 8–512 tokens and 1–5 repetitions")
    ident = identity(model, server)
    exe = locate_bench(bench)
    results, failures = [], []
    configs = candidates(ident["host"], ident["devices"], threads, gpu)
    measure_options = {"cancellation": cancellation} if cancellation is not None else {}
    for index, config in enumerate(configs, 1):
        device = "CPU" if config["device"] == "none" else config["device"]
        progress(f"Candidate {index}/{len(configs)} · {device} · {config['threads']} threads")
        try:
            results.append(measure(exe, model, config, tokens, repetitions, **measure_options))
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            failures.append({"config": config, "error": str(exc)})
            progress(f"Skipped: {exc}")
    if not results:
        raise ValueError("All benchmark configurations failed")
    results.sort(key=lambda r: r["mean_tps"], reverse=True)
    profile = {"schema": SCHEMA, "identity": ident, "bench": stamp(exe),
               "tokens": tokens, "repetitions": repetitions, "metric": "mean decode tokens/s",
               "selected": results[0]["config"], "results": results, "failures": failures}
    path = profile_path(ident, directory)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Unique temp file allows simultaneous calibrations without partial JSON reads.
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent,
                                     suffix=".tmp", delete=False) as f:
        tmp = Path(f.name)
        json.dump(profile, f, indent=2)
    try:
        with cancellation.pending() if cancellation is not None else nullcontext():
            tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return path, profile


def load_profile(model, server=None, directory=None):
    ident = identity(model, server)
    path = profile_path(ident, directory)
    if not path.is_file():
        return None
    profile = json.loads(path.read_text(encoding="utf8"))
    if profile.get("schema") != SCHEMA or profile.get("identity") != ident:
        return None
    selected = profile.get("selected", {})
    allowed = {"none"} | {d["id"] for d in ident["devices"]}
    if (selected.get("device") not in allowed or selected.get("flash") != "on"
            or type(selected.get("threads")) is not int or selected["threads"] < 1
            or selected.get("gpu_layers") != (0 if selected.get("device") == "none" else 99)):
        return None
    return selected



def launch_options(config):
    return ["--device", config["device"], "-ngl", str(config["gpu_layers"]),
            "-t", str(config["threads"]), "-fa", config["flash"]]
