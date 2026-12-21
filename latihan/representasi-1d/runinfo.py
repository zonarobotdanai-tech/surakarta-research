"""Info run untuk aturan pencatatan RESEARCH_BRIEF 1.3:
ID, tanggal, commit git, hardware, puncak memori."""

import datetime
import json
import os
import platform
import resource
import subprocess


def git(*args):
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def cpu_name():
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def peak_rss_mb():
    """Puncak memori proses ini sejauh ini (Linux: ru_maxrss dalam KB)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def run_info(run_id, config):
    status = git("status", "--porcelain", "--", ".")
    return {
        "run_id": run_id,
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": bool(status),           # True = ada perubahan belum di-commit
        "python": platform.python_version(),
        "cpu": cpu_name(),
        "threads_used": 1,
        "logical_cpus": os.cpu_count(),
        "config": config,
    }


def write_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
