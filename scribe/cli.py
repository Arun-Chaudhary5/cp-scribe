"""scribe: you design the algorithm, your AI agent only types it as C++."""
import argparse
import sys
import time
from pathlib import Path

from scribe import build, journal, judge, problem, prompts, stress, translate

VERDICTS = {"AC": judge.AC, "WA": judge.WA, "TLE": judge.TLE, "RE": judge.RE, "CE": judge.CE}


def _load(path):
    p = problem.load(path)
    s = journal.register(p)
    return p, s


def cmd_new(a):
    path = Path(a.file)
    if path.exists():
        sys.exit(f"{path} already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(problem.TEMPLATE.format(name=path.stem, topic=a.topic))
    print(f"Wrote {path}. Fill it in, then: scribe check {path}")


def cmd_packet(a):
    p = problem.load(a.file)
    print(prompts.TRANSCRIBER + "\n\n" + prompts.TRANSLATE_TASK + problem.view_for(p, a.which))


def cmd_check(a):
    p, s = _load(a.file)
    if s["mode"] == "manual":
        sys.exit(f"Manual mode ({s['reason']}): no AI on this problem. Write the C++ yourself.")
    qs = translate.gap_check(problem.view_for(p, a.which))
    if not qs:
        print("Gap check: nothing too vague to code.")
    for q in qs:
        print("  ?", q)


def cmd_translate(a):
    p, s = _load(a.file)
    print(f"Mode: {s['mode']}")
    try:
        code = build.get_code(p, a.which)
    except build.Blocked as e:
        sys.exit(str(e))
    if code is None:
        sys.exit(1)
    print(f"Saved {p.work_dir / (a.which + '.cpp')}")


def _source(p, s, code_arg):
    if code_arg:
        return Path(code_arg).read_text()
    if s["mode"] == "manual":
        sys.exit("Manual mode: pass your own file with --code")
    f = p.work_dir / "solution.cpp"
    if not f.exists():
        sys.exit("No translation yet: scribe translate " + str(p.path))
    return f.read_text()


def cmd_run(a):
    p, s = _load(a.file)
    vs = judge.run_samples(_source(p, s, a.code), p.samples, p.time_limit, p.memory_limit)
    for i, v in enumerate(vs, 1):
        print(f"sample {i}: {v}")
    overall = next((v for v in vs if v != judge.AC), judge.AC)
    journal.add("attempt", p.path, source="samples", verdict=overall, mode=s["mode"],
                steps_hash=p.steps_hash())
    if overall == judge.AC:
        print("All samples pass. Submit on the judge yourself, then: scribe judged FILE AC|WA|TLE|RE|CE")


def cmd_judged(a):
    p, s = _load(a.file)
    v = VERDICTS[a.verdict.upper()]
    journal.add("attempt", p.path, source="judge", verdict=v, mode=s["mode"], steps_hash=p.steps_hash())
    print(f"Logged judge verdict: {v}")
    if v != judge.AC:
        print("Before you change your steps, record it: scribe record FILE --input FILE --step N --cause ...")


def cmd_record(a):
    p, _ = _load(a.file)
    inp = Path(a.input)
    if not inp.exists() or not inp.read_text().strip():
        sys.exit(f"{inp}: the breaking input must be a non-empty file")
    journal.add("record", p.path, input=inp.read_text(), step=a.step, cause=a.cause,
                steps_hash=p.steps_hash())
    print("Recorded. You can edit your steps now.")


def cmd_stress(a):
    p, s = _load(a.file)
    try:
        sol = _source(p, s, a.code) if (a.code or s["mode"] == "manual") else build.get_code(p, "solution")
        brute = build.get_code(p, "brute")
        gen = build.get_code(p, "generator")
    except build.Blocked as e:
        sys.exit(str(e))
    if None in (sol, brute, gen):
        sys.exit(1)
    r = stress.run(sol, brute, gen, p.time_limit, p.memory_limit, p.work_dir / "breaks", a.seed, a.runs)
    if r["result"] == "differ":
        print(f"Breaks at seed {r['seed']}: {r['verdict']}. Input saved to {r['input']}")
        journal.add("attempt", p.path, source="stress", verdict=r["verdict"], mode=s["mode"],
                    steps_hash=p.steps_hash(), seed=r["seed"])
    elif r["result"] == "passed":
        print(f"No difference in {r['runs']} runs (seeds {a.seed}..{a.seed + a.runs - 1}).")
    else:
        sys.exit(r["message"])


def cmd_stats(a):
    months = journal.stats()
    if not months:
        print("No manual-mode problems logged yet.")
        return
    print(f"{'month':8} {'problems':>8} {'solved':>6} {'avg tries':>9} {'avg min':>7}  verdicts / causes")
    for m, d in months.items():
        avg = lambda xs: f"{sum(xs) / len(xs):.1f}" if xs else "-"
        vs = ", ".join(f"{k} {n}" for k, n in d["verdicts"].items())
        cs = ", ".join(f"{k} {n}" for k, n in d["causes"].items())
        print(f"{m:8} {d['problems']:>8} {d['solved']:>6} {avg(d['attempts']):>9} {avg(d['minutes']):>7}  "
              f"{vs}{' / ' + cs if cs else ''}")


def cmd_status(a):
    p = problem.load(a.file)
    s = journal.start_of(p.path) or journal.register(p)
    attempts = [
        event for event in journal.events()
        if event.get("kind") == "attempt"
        and event.get("source") == "judge"
        and event.get("problem") == str(p.path.resolve())
    ]
    reason = s.get("reason") or "not a new topic or every fifth problem"
    print(f"Mode: {s['mode']} ({reason})")
    print(f"Judge attempts: {len(attempts)}")
    print(f"Last verdict: {attempts[-1]['verdict'] if attempts else 'none'}")
    if journal.blocking_failure(p):
        print("Record before editing steps: yes")
        print("  scribe record FILE --input FILE --step N --cause ...")
    else:
        print("Record before editing steps: no")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="scribe", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    which = dict(choices=["solution", "brute", "generator"], default="solution")

    x = sub.add_parser("new", help="write a blank problem file"); x.add_argument("file"); x.add_argument("--topic", required=True); x.set_defaults(f=cmd_new)
    x = sub.add_parser("packet", help="print exactly what the translator would see"); x.add_argument("file"); x.add_argument("--which", **which); x.set_defaults(f=cmd_packet)
    x = sub.add_parser("check", help="gap check: questions about vague steps"); x.add_argument("file"); x.add_argument("--which", **which); x.set_defaults(f=cmd_check)
    x = sub.add_parser("translate", help="translate your steps to C++"); x.add_argument("file"); x.add_argument("--which", **which); x.set_defaults(f=cmd_translate)
    x = sub.add_parser("run", help="compile and run the samples"); x.add_argument("file"); x.add_argument("--code"); x.set_defaults(f=cmd_run)
    x = sub.add_parser("judged", help="log the verdict you got on the judge"); x.add_argument("file"); x.add_argument("verdict", choices=list(VERDICTS) + [k.lower() for k in VERDICTS]); x.set_defaults(f=cmd_judged)
    x = sub.add_parser("record", help="record a failure before editing your steps"); x.add_argument("file"); x.add_argument("--input", required=True); x.add_argument("--step", type=int, required=True); x.add_argument("--cause", choices=journal.CAUSES, required=True); x.set_defaults(f=cmd_record)
    x = sub.add_parser("stress", help="random tests vs a brute force until outputs differ"); x.add_argument("file"); x.add_argument("--code"); x.add_argument("--seed", type=int, default=1); x.add_argument("--runs", type=int, default=500); x.set_defaults(f=cmd_stress)
    x = sub.add_parser("stats", help="manual-mode results by month"); x.set_defaults(f=cmd_stats)
    x = sub.add_parser("status", help="show mode and judge history for a problem"); x.add_argument("file"); x.set_defaults(f=cmd_status)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
