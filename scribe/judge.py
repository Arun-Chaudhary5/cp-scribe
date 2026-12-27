"""Compile with g++ and run with time/memory limits. NOT a secure sandbox: the program runs
as you, with your files and network. Only run code you are willing to run yourself."""
import math
import resource
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

AC, WA, TLE, RE, CE = "accepted", "wrong answer", "time limit", "runtime error", "compile error"


@dataclass
class Compiled:
    ok: bool
    binary: Path | None
    errors: str
    tmp: tempfile.TemporaryDirectory | None


def compile_cpp(source: str) -> Compiled:
    tmp = tempfile.TemporaryDirectory(prefix="scribe-run-")
    src, exe = Path(tmp.name) / "main.cpp", Path(tmp.name) / "main"
    src.write_text(source)
    try:
        r = subprocess.run(["g++", "-std=c++17", "-O2", "-o", str(exe), str(src)],
                           capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return Compiled(False, None, "compiler timed out", tmp)
    return Compiled(r.returncode == 0, exe if r.returncode == 0 else None, r.stderr, tmp)


def run(binary: Path, stdin: str, time_limit: float, memory_mb: int, args=()) -> tuple[str, str, float]:
    """Returns (status, stdout, seconds). status is AC when it exited cleanly in time."""
    cpu = int(time_limit) + 1

    def limits():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 1))
        mem = memory_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))

    t0 = time.monotonic()
    try:
        r = subprocess.run([str(binary), *map(str, args)], input=stdin, capture_output=True,
                           text=True, timeout=time_limit * 2 + 1, preexec_fn=limits,
                           cwd=binary.parent)
    except subprocess.TimeoutExpired:
        return TLE, "", time.monotonic() - t0
    dt = time.monotonic() - t0
    if dt > time_limit or r.returncode == -24:  # -24 = SIGXCPU, the CPU limit
        return TLE, r.stdout, dt
    if r.returncode != 0:
        return RE, r.stdout, dt
    return AC, r.stdout, dt


def same_output(got: str, want: str, float_tolerance: float | None = None) -> bool:
    got_tokens, want_tokens = got.split(), want.split()
    if float_tolerance is None:
        return got_tokens == want_tokens
    if len(got_tokens) != len(want_tokens):
        return False
    for got_token, want_token in zip(got_tokens, want_tokens):
        if got_token == want_token:
            continue
        try:
            got_number, want_number = float(got_token), float(want_token)
        except ValueError:
            return False
        if not math.isclose(got_number, want_number,
                            rel_tol=float_tolerance, abs_tol=float_tolerance):
            return False
    return True


def verdict(binary: Path, stdin: str, want: str, time_limit: float, memory_mb: int,
            float_tolerance: float | None = None) -> str:
    status, out, _ = run(binary, stdin, time_limit, memory_mb)
    if status != AC:
        return status
    return AC if same_output(out, want, float_tolerance) else WA


def run_samples(source: str, samples: list, time_limit: float, memory_mb: int,
                float_tolerance: float | None = None) -> list[str]:
    """One verdict per sample, or [CE] if it does not compile. Nothing else is shown."""
    c = compile_cpp(source)
    if not c.ok:
        return [CE]
    try:
        return [verdict(c.binary, s["input"].lstrip("\n"), s["output"], time_limit, memory_mb,
                        float_tolerance)
                for s in samples]
    finally:
        c.tmp.cleanup()
