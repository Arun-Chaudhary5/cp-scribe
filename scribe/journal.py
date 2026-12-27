"""The practice log (JSONL) and the rules built on it: manual mode, record-before-edit, stats."""
import json
import os
import time
from collections import defaultdict
from pathlib import Path

CAUSES = ("wrong-idea", "missed-case", "too-slow", "translation-error")
MANUAL_EVERY = 5


def home() -> Path:
    d = Path(os.environ.get("SCRIBE_HOME", Path(__file__).resolve().parent.parent / "logs"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def _file() -> Path:
    return home() / "log.jsonl"


def events() -> list[dict]:
    f = _file()
    if not f.exists():
        return []
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()]


def add(kind: str, problem, **data) -> dict:
    e = {"kind": kind, "problem": str(Path(problem).resolve()), "ts": time.time(), **data}
    with _file().open("a") as f:
        f.write(json.dumps(e) + "\n")
    return e


def _of(problem) -> list[dict]:
    key = str(Path(problem).resolve())
    return [e for e in events() if e["problem"] == key]


def start_of(problem) -> dict | None:
    return next((e for e in _of(problem) if e["kind"] == "start"), None)


def register(p) -> dict:
    """First touch decides the mode: a new topic, or every fifth problem, is manual."""
    s = start_of(p.path)
    if s:
        return s
    starts = [e for e in events() if e["kind"] == "start"]
    new_topic = p.topic.lower() not in {e["topic"].lower() for e in starts}
    fifth = (len(starts) + 1) % MANUAL_EVERY == 0
    mode = "manual" if new_topic or fifth else "assisted"
    reason = "new topic" if new_topic else "every fifth problem" if fifth else ""
    return add("start", p.path, topic=p.topic, mode=mode, reason=reason)


def blocking_failure(p) -> dict | None:
    """A failure with no record after it, whose steps differ from the current steps."""
    last_fail = None
    for e in _of(p.path):
        if e["kind"] == "attempt" and e["verdict"] != "accepted":
            last_fail = e
        elif e["kind"] == "record":
            last_fail = None
    if last_fail and last_fail.get("steps_hash") != p.steps_hash():
        return last_fail
    return None


def stats() -> dict:
    """Manual-mode results by month: problems, solved on the judge, attempts, minutes, causes."""
    by_problem = defaultdict(list)
    for e in events():
        by_problem[e["problem"]].append(e)
    months = defaultdict(lambda: {"problems": 0, "solved": 0, "attempts": [], "minutes": [],
                                  "verdicts": defaultdict(int), "causes": defaultdict(int)})
    for evs in by_problem.values():
        start = next((e for e in evs if e["kind"] == "start"), None)
        if not start or start["mode"] != "manual":
            continue
        m = months[time.strftime("%Y-%m", time.localtime(start["ts"]))]
        m["problems"] += 1
        judged = [e for e in evs if e["kind"] == "attempt" and e.get("source") == "judge"]
        for e in judged:
            m["verdicts"][e["verdict"]] += 1
        for e in evs:
            if e["kind"] == "record":
                m["causes"][e["cause"]] += 1
        ac = next((i for i, e in enumerate(judged) if e["verdict"] == "accepted"), None)
        if ac is not None:
            m["solved"] += 1
            m["attempts"].append(ac + 1)
            m["minutes"].append((judged[ac]["ts"] - start["ts"]) / 60)
    return dict(sorted(months.items()))
