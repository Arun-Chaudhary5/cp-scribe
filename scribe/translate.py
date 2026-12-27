"""Gap check, translation, syntax-only fixes, and the block-to-step check."""
import difflib
import re
from dataclasses import dataclass, field

from scribe import agent, prompts

CODE_RE = re.compile(r"```(?:cpp|c\+\+|cc)?\s*\n(.*?)```", re.S | re.I)
QUESTION_RE = re.compile(r"^\s*QUESTION:\s*(.+)$", re.M)
LABEL_RE = re.compile(r"//\s*step\s+(\d+)\b", re.I)
# Lines that need no step label: includes, using, main's shell, braces, I/O speed-ups, comments.
UNLABELED_OK = re.compile(
    r"^\s*(#include\b.*|using\s+namespace\s+std\s*;|int\s+main\s*\(.*\)\s*\{?|[{}]\s*;?|"
    r"return\s+0\s*;|ios(_base)?::sync_with_stdio\(\s*(false|0)\s*\)\s*;.*|"
    r"(std::)?cin\.tie\(.*\)\s*;.*|//.*|/\*.*\*/|)\s*$"
)


@dataclass
class Reply:
    code: str | None = None
    questions: list = field(default_factory=list)
    raw: str = ""


def parse_reply(text: str) -> Reply:
    qs = [q.strip() for q in QUESTION_RE.findall(text)]
    m = CODE_RE.search(text)
    if qs:  # any question means stop: never take code that came with a question
        return Reply(questions=qs, raw=text)
    if m:
        return Reply(code=m.group(1).rstrip() + "\n", raw=text)
    return Reply(questions=[f"(agent replied with neither code nor a question) {text.strip()[:300]}"], raw=text)


@dataclass
class BlockReport:
    unlabeled: list = field(default_factory=list)   # (line_no, text) of code with no step label
    unknown: list = field(default_factory=list)     # step numbers used that are not in the steps
    missing: list = field(default_factory=list)     # steps that have no labelled code

    @property
    def ok(self):
        return not (self.unlabeled or self.unknown or self.missing)

    def lines(self):
        out = [f"FLAG line {n}: code matches none of your steps: {t.strip()}" for n, t in self.unlabeled]
        out += [f"FLAG: label for step {s}, but you have no step {s}" for s in self.unknown]
        out += [f"FLAG: step {s} has no labelled code" for s in self.missing]
        return out


def check_blocks(code: str, n_steps: int) -> BlockReport:
    # shortcut: a line belongs to the last label above it, so extra logic placed right after a
    # labelled block is not caught here; the faithfulness set is what tests that.
    rep, seen, current = BlockReport(), set(), None
    for no, line in enumerate(code.splitlines(), 1):
        m = LABEL_RE.search(line)
        if m:
            current = int(m.group(1))
            seen.add(current)
            if not 1 <= current <= n_steps:
                rep.unknown.append(current)
            continue
        if current is None and not UNLABELED_OK.match(line):
            rep.unlabeled.append((no, line))
    rep.missing = [s for s in range(1, n_steps + 1) if s not in seen]
    return rep


def gap_check(view: str, cmd=None) -> list:
    text = agent.ask(prompts.GAP_SYSTEM, prompts.GAP_TASK + view, cmd)
    if text.strip().upper() == "NONE":
        return []
    return [q.strip() for q in QUESTION_RE.findall(text)] or [text.strip()]


def translate(view: str, cmd=None) -> Reply:
    return parse_reply(agent.ask(prompts.TRANSCRIBER, prompts.TRANSLATE_TASK + view, cmd))


def syntax_fix(view: str, code: str, errors: str, cmd=None) -> Reply:
    task = (prompts.FIX_TASK + view + "\nCODE:\n```cpp\n" + code + "```\n\nCOMPILER ERRORS:\n"
            + errors[:4000])
    return parse_reply(agent.ask(prompts.FIX_SYSTEM, task, cmd))


def diff(old: str, new: str) -> str:
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                        "before-fix.cpp", "after-fix.cpp"))
