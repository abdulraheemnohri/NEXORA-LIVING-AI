"""Conservative host hardware inventory. Detection is not proof of kernel access."""
import os
import platform
import re
from pathlib import Path


def _cpu_flags():
    candidates = [Path("/proc/cpuinfo")]
    for path in candidates:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for line in text.splitlines():
                if line.startswith(("flags", "features")) and ":" in line:
                    return sorted(set(line.split(":", 1)[1].split()))
        except OSError:
            pass
    return []


def hardware_inventory():
    machine = platform.machine().lower()
    system = platform.system().lower()
    flags = _cpu_flags()
    cpu_features = []
    for feature in ("sse2", "avx", "avx2", "avx512f", "amx_tile", "amx_int8", "neon", "asimd", "sve", "sve2"):
        if feature in flags:
            cpu_features.append(feature)
    if not cpu_features:
        if machine in {"aarch64", "arm64"}:
            cpu_features.append("arm64-baseline (OS-visible; feature details unavailable)")
        elif machine in {"x86_64", "amd64"}:
            cpu_features.append("x86_64-baseline (feature flags unavailable)")

    # Environment variables are hints only; they never mark an accelerator verified.
    hints = {
        "qualcomm_hexagon": bool(os.getenv("NSEE_HEXAGON_SDK_ROOT")),
        "cuda": bool(os.getenv("CUDA_PATH") or os.getenv("CUDA_HOME")),
        "rocm": bool(os.getenv("ROCM_PATH") or os.getenv("HIP_PATH")),
        "intel_oneapi": bool(os.getenv("ONEAPI_ROOT")),
        "apple_metal": system == "darwin",
    }
    accelerators = []
    for name, hint in hints.items():
        accelerators.append({
            "name": name,
            "state": "toolchain-hint-only" if hint else "not-probed",
            "programmable": False,
            "verified": False,
            "note": "A toolchain/environment hint is not hardware or kernel verification." if hint
                    else "No reliable device-level probe is implemented for this accelerator.",
        })
    return {
        "host": {"os": platform.platform(), "system": system, "machine": machine,
                 "processor": platform.processor() or "unknown"},
        "cpu": {"logical_cores": os.cpu_count() or 1, "features": cpu_features},
        "accelerators": accelerators,
        "execution": {"runtime": "NSEE", "portable_cpu_reference": "source-available",
                      "native_model_inference": "not-integrated",
                      "llama_cpp": "excluded", "qualcomm_qnn": "excluded"},
        "honesty": "Detected hardware, programmable interfaces and verified kernels are reported separately.",
    }
