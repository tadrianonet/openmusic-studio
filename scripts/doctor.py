"""Read-only hardware/dependency probe; never stores device identifiers."""
import importlib.util
import json
import platform
import shutil
import subprocess


def command(args):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=20)
        return {"ok": result.returncode == 0, "output": result.stdout.strip() or result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"ok": False, "output": str(error)}


def diagnose():
    hardware = command(["system_profiler", "SPHardwareDataType", "-json"])
    details = {}
    if hardware["ok"]:
        try:
            raw = json.loads(hardware["output"])["SPHardwareDataType"][0]
            details = {key: raw[key] for key in ("machine_name", "chip_type", "physical_memory") if key in raw}
        except (ValueError, KeyError, IndexError):
            pass
    return {
        "architecture": platform.machine(), "os": platform.mac_ver()[0],
        "python": platform.python_version(), "hardware": details,
        "free_disk_bytes": shutil.disk_usage(".").free,
        "executables": {name: shutil.which(name) for name in
                        ("git", "brew", "node", "pnpm", "uv", "ffmpeg", "ffprobe", "ollama")},
        "modules": {name: importlib.util.find_spec(name) is not None for name in
                    ("mlx", "torch", "fastapi", "sqlalchemy", "pytest", "acestep")},
        "metal": command(["system_profiler", "SPDisplaysDataType", "-json"]),
        "note": "MPS/MLX require an actual runtime probe after installation; not inferred from hardware.",
    }


if __name__ == "__main__":
    print(json.dumps(diagnose(), indent=2, ensure_ascii=False))
