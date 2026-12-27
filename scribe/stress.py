"""Stress test: seeded generator vs brute force vs your solution, until outputs differ."""
from pathlib import Path

from scribe import judge


def run(sol: str, brute: str, gen: str, time_limit: float, memory_mb: int,
        out_dir: Path, seed: int = 1, runs: int = 500,
        float_tolerance: float | None = None) -> dict:
    """Returns {"result": "differ"|"passed"|"error", ...}. Never says why outputs differ."""
    built = {}
    for name, src in (("solution", sol), ("brute", brute), ("generator", gen)):
        c = judge.compile_cpp(src)
        if not c.ok:
            return {"result": "error", "message": f"{name}: {judge.CE}"}
        built[name] = c
    try:
        g, b, s = built["generator"].binary, built["brute"].binary, built["solution"].binary
        slow = max(10.0, time_limit * 10)
        first = judge.run(g, "", slow, memory_mb, args=[seed])
        again = judge.run(g, "", slow, memory_mb, args=[seed])
        if first[0] != judge.AC or first[1] != again[1]:
            return {"result": "error", "message": "generator is not reproducible from its seed"
                    if first[0] == judge.AC else f"generator: {first[0]}"}
        for k in range(seed, seed + runs):
            st, case, _ = judge.run(g, "", slow, memory_mb, args=[k])
            if st != judge.AC:
                return {"result": "error", "message": f"generator: {st} at seed {k}"}
            bst, want, _ = judge.run(b, case, slow, memory_mb)
            if bst != judge.AC:
                return {"result": "error", "message": f"brute force: {bst} at seed {k}"}
            v = judge.verdict(s, case, want, time_limit, memory_mb, float_tolerance)
            if v != judge.AC:
                out_dir.mkdir(parents=True, exist_ok=True)
                path = out_dir / f"seed-{k}.txt"
                path.write_text(case)
                return {"result": "differ", "seed": k, "verdict": v, "input": str(path)}
        return {"result": "passed", "runs": runs}
    finally:
        for c in built.values():
            c.tmp.cleanup()
