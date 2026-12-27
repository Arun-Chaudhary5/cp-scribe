"""Get C++ for one step list (solution, brute or generator): cached, translated, syntax-fixed."""
import sys

from scribe import journal, judge, translate
from scribe.problem import Problem, steps_for, view_for

MAX_FIXES = 2


class Blocked(Exception):
    pass


def say(*a):
    print(*a, file=sys.stderr)


def get_code(p: Problem, which: str = "solution", cmd=None) -> str | None:
    """Returns code, or None when the translator asked questions (printed for you)."""
    steps = steps_for(p, which)
    if not steps:
        raise Blocked(f"no {which} steps in {p.path}")
    start = journal.start_of(p.path)
    if which == "solution" and start and start["mode"] == "manual":
        raise Blocked("this problem is in manual mode: write the C++ yourself and use `scribe run --code`")
    fail = journal.blocking_failure(p)
    if fail:
        raise Blocked("your steps changed after a failure that is not recorded yet.\n"
                      "Record it first: scribe record PROBLEM --input FILE --step N --cause "
                      + "|".join(journal.CAUSES))
    h = p.steps_hash(steps)
    src, hfile = p.work_dir / f"{which}.cpp", p.work_dir / f"{which}.hash"
    if src.exists() and hfile.exists() and hfile.read_text() == h:
        return src.read_text()

    view = view_for(p, which)
    reply = translate.translate(view, cmd)
    journal.add("translation", p.path, which=which, steps_hash=h,
                result="question" if reply.questions else "code")
    if reply.questions:
        say(f"The translator needs answers before it can write the {which}. Edit your steps:")
        for q in reply.questions:
            say("  ?", q)
        return None
    code = reply.code
    for _ in range(MAX_FIXES):
        c = judge.compile_cpp(code)
        c.tmp.cleanup()
        if c.ok:
            break
        fixed = translate.syntax_fix(view, code, c.errors, cmd)
        if fixed.questions:
            say("Compile error the translator will not fix without changing logic:")
            for q in fixed.questions:
                say("  ?", q)
            break
        d = translate.diff(code, fixed.code)
        say("Syntax-only fix applied. Check that no logic changed:\n" + d)
        journal.add("syntax_fix", p.path, which=which, diff=d)
        code = fixed.code
    for line in translate.check_blocks(code, len(steps)).lines():
        say(line)
    p.work_dir.mkdir(parents=True, exist_ok=True)
    src.write_text(code)
    hfile.write_text(h)
    return code
