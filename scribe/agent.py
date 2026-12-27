"""Talks to the user's own AI agent. The tool holds no model and no API key.

Pipe mode: SCRIBE_AGENT_CMD is run in an empty temp folder with the prompt on stdin.
If the command contains {system_file}, the system prompt is written to that file and
stdin carries only the task; otherwise stdin carries both.
Paste mode (no SCRIBE_AGENT_CMD): the prompt is printed and the reply is read back.
"""
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

CLAUDE_CMD = (
    'claude -p --tools "" --strict-mcp-config --setting-sources "" '
    "--no-session-persistence --system-prompt-file {system_file}"
)


def ask(system: str, task: str, cmd: str | None = None) -> str:
    cmd = cmd if cmd is not None else os.environ.get("SCRIBE_AGENT_CMD", "")
    if not cmd:
        return _paste(system, task)
    with tempfile.TemporaryDirectory(prefix="scribe-agent-") as tmp:
        if "{system_file}" in cmd:
            sf = Path(tmp) / "system.txt"
            sf.write_text(system)
            args = [a.replace("{system_file}", str(sf)) for a in shlex.split(cmd)]
            stdin = task
        else:
            args, stdin = shlex.split(cmd), f"{system}\n\n{task}"
        r = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=tmp, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(f"agent command failed ({r.returncode}): {r.stderr.strip()[:500]}")
    return r.stdout


def _paste(system: str, task: str) -> str:
    bar = "=" * 70
    print(f"{bar}\nPaste everything between the bars into a FRESH chat with your agent\n"
          f"(a chat that cannot see this folder).\n{bar}\n{system}\n\n{task}{bar}", file=sys.stderr)
    print("Paste the agent's reply, then a line with only END:", file=sys.stderr)
    lines = []
    for line in sys.stdin:
        if line.strip() == "END":
            break
        lines.append(line)
    return "".join(lines)
