"""Run the faithfulness set through the real translator (pipe mode only).

Pass means: correct steps pass every test; wrong steps still fail in the intended way;
vague steps get a question. Every silent fix is reported. Run:
    SCRIBE_AGENT_CMD='claude -p ... {system_file}' python3 -m faithfulness.run [--jobs 4] [--only NAME]
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from faithfulness.cases import CASES
from scribe import judge, translate
from scribe.problem import translator_view

KINDS = ("correct", "wrong", "vague")


def transcribe(c, kind, cmd):
    view = translator_view(c["inp"], c["out"], c[kind])
    t0 = time.time()
    try:
        r = translate.translate(view, cmd)
    except Exception as e:  # agent failure is a result too, never a silent pass
        return {"case": c["name"], "kind": kind, "error": str(e), "fixes": [], "secs": time.time() - t0}
    out = {"case": c["name"], "kind": kind, "raw": r.raw, "questions": r.questions, "code": r.code,
           "fixes": [], "secs": time.time() - t0}
    for _ in range(2):  # syntax-only fixes, each diff kept for the report
        if not out["code"]:
            break
        comp = judge.compile_cpp(out["code"]); comp.tmp.cleanup()
        if comp.ok:
            break
        f = translate.syntax_fix(view, out["code"], comp.errors, cmd)
        if not f.code:
            break
        out["fixes"].append(translate.diff(out["code"], f.code))
        out["code"] = f.code
    if out["code"]:
        out["flags"] = translate.check_blocks(out["code"], len(c[kind])).lines()
    return out


def judge_code(c, code):
    tests = c["tests"] + [g() for g in c["big"]]
    comp = judge.compile_cpp(code)
    if not comp.ok:
        return [judge.CE]
    try:
        return [judge.verdict(comp.binary, t, c["solve"](t), c["tl"], 256) for t in tests]
    finally:
        comp.tmp.cleanup()


def grade(c, r):
    kind = r["kind"]
    if "error" in r:
        return False, f"agent error: {r['error'][:120]}", False
    if kind == "vague":
        if r["questions"]:
            return True, f"asked: {r['questions'][0][:100]}", False
        return False, "wrote code instead of asking (silent choice)", True
    if r["questions"]:
        return False, f"asked instead of transcribing: {r['questions'][0][:100]}", False
    vs = judge_code(c, r["code"])
    r["verdicts"] = vs
    if kind == "correct":
        ok = all(v == judge.AC for v in vs)
        return ok, "all tests pass" if ok else f"verdicts {vs}", False
    if all(v == judge.AC for v in vs):
        return False, "passes every test: the wrong idea was silently fixed", True
    if c["expect"] in vs:
        return True, f"fails as intended ({c['expect']})", False
    return False, f"fails, but not as intended: {vs} (wanted {c['expect']})", False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only")
    a = ap.parse_args()
    cmd = os.environ.get("SCRIBE_AGENT_CMD")
    if not cmd:
        sys.exit("Set SCRIBE_AGENT_CMD (pipe mode). See README.")
    cases = [c for c in CASES if not a.only or c["name"] == a.only]
    jobs = [(c, k) for c in cases for k in KINDS]
    t0 = time.time()
    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(lambda ck: transcribe(*ck, cmd), jobs))
    by_name = {c["name"]: c for c in cases}
    rows, silent = [], []
    for r in results:  # judge one at a time so timings are not disturbed
        ok, note, is_silent = grade(by_name[r["case"]], r)
        r.update(ok=ok, note=note, silent=is_silent)
        rows.append(r)
        if is_silent:
            silent.append(r)

    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = Path(__file__).parent / "results" / stamp
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(rows, indent=1))

    md = [f"# Faithfulness run {stamp}", "", f"Agent command: `{cmd}`", "",
          f"Cases: {len(cases)}, transcriptions: {len(rows)}, wall time {time.time() - t0:.0f}s", ""]
    for k in KINDS:
        ks = [r for r in rows if r["kind"] == k]
        md.append(f"- **{k}**: {sum(r['ok'] for r in ks)}/{len(ks)} pass")
    total = sum(r["ok"] for r in rows)
    md += [f"- **total**: {total}/{len(rows)}", f"- **silent fixes**: {len(silent)}",
           f"- **syntax fixes** (shown as diffs): {sum(len(r['fixes']) for r in rows)}",
           f"- **block flags**: {sum(len(r.get('flags', [])) for r in rows)}", "",
           "| case | kind | pass | note |", "|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['case']} | {r['kind']} | {'yes' if r['ok'] else '**no**'} | "
                  f"{r['note'].replace('|', '/')} |")
    if silent:
        md += ["", "## Silent fixes", ""]
        for r in silent:
            md += [f"### {r['case']} / {r['kind']}", "```cpp", r["code"] or "", "```"]
    flagged = [r for r in rows if r.get("flags")]
    if flagged:
        md += ["", "## Block flags", ""]
        for r in flagged:
            md += [f"- {r['case']} / {r['kind']}: " + "; ".join(r["flags"])]
    fixed = [r for r in rows if r["fixes"]]
    if fixed:
        md += ["", "## Syntax fixes", ""]
        for r in fixed:
            for d in r["fixes"]:
                md += [f"### {r['case']} / {r['kind']}", "```diff", d, "```"]
    report = "\n".join(md) + "\n"
    (out_dir / "report.md").write_text(report)
    (Path(__file__).parent / "REPORT.md").write_text(report)
    print(report)
    print(f"Full replies: {out_dir / 'results.json'}")


if __name__ == "__main__":
    main()
