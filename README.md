# cp-scribe

A local-first practice tool for competitive programming. **You design the algorithm. Your AI
agent only types it as C++17.** It exists for learning: not for profit, and **not for use in
rated contests**.

The tool contains no model and needs no API key. It hands a short, filtered packet to an
agent you already use (Claude Code, or any other agent with a command-line mode) and checks
what comes back.

## The rule: the translator must not be able to solve the problem

- The translator sees only three things: the **input format**, the **output format** and
  **your numbered steps**. It never sees the statement, problem name, link, constraints,
  samples or test results. That includes the gap check. `scribe packet FILE` prints exactly
  what it would see.
- Its system prompt says it is a transcriber, not a solver. It writes exactly what the steps
  say, mistakes included, and asks a question whenever a step can be read two ways or a type
  or container is not named.
- On a compile error it may fix syntax only, and you are always shown the diff.
- Any code that sits outside a `// step N` block is flagged. Includes, `main`, braces and
  input/output speed-up lines are the only exceptions. Steps with no code are flagged too.
- When a solution fails, you see the verdict and nothing else: wrong answer, time limit,
  runtime error or compile error. The tool never diagnoses and never hints.

### Isolation depends on how you connect the agent

| Mode | How | Can the translator read your statement? |
|---|---|---|
| Pipe (recommended) | set `SCRIBE_AGENT_CMD` | No. It runs in an empty temp folder with no tools |
| Paste | leave it unset | Only if you paste into a chat that can see this folder. Use a fresh one |

For Claude Code:

```bash
export SCRIBE_AGENT_CMD='claude -p --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --system-prompt-file {system_file}'
```

`{system_file}` is replaced with a temp file that holds the system prompt, and the task
arrives on stdin. If your agent has no system-prompt flag, leave `{system_file}` out and both
parts arrive on stdin. Don't run the translation inside the same agent session where you
wrote the statement.

## Install

Python 3.11+ and g++ (`sudo dnf install gcc-c++` or `sudo apt install g++`). No Python
dependencies.

```bash
pip install -e .        # gives you the `scribe` command; or use `python3 -m scribe`
```

## Flow

```bash
scribe new problems/abc.toml --topic "prefix sums"   # write a blank problem file
# fill in: limits, formats, constraints, samples, and your approach as numbered steps
scribe check problems/abc.toml       # gap check: only questions about what is too vague to code
scribe translate problems/abc.toml   # C++ from your steps, saved to problems/.scribe/abc/solution.cpp
scribe run problems/abc.toml         # compile and run the samples: one verdict per sample
# submit on the judge yourself, then log what it said:
scribe judged problems/abc.toml WA
```

See `examples/pair-count.toml` for a complete file. In TOML, `steps` must come **before**
the first `[[samples]]` table, otherwise it ends up inside that table. The tool refuses such a
file.

### When a solution fails

```bash
scribe stress problems/abc.toml --seed 1 --runs 500
```

Your `[stress]` section describes a random-input generator and a brute force **in words**.
Both are translated under the same rules. The generator gets a seed in `argv[1]`, and the tool
rejects a generator that gives different output for the same seed. Runs continue until the
brute force and your solution disagree, and the breaking input is saved to
`.scribe/<problem>/breaks/seed-N.txt`. You get the seed, the verdict and the file. You don't
get the expected output and you don't get the reason.

Once your steps have failed, you must record what happened before the tool will translate
changed steps:

```bash
scribe record problems/abc.toml --input breaks/seed-17.txt --step 3 --cause missed-case
# causes: wrong-idea | missed-case | too-slow | translation-error
```

## Keeping your own coding alive

- The first problem in a **new topic** is solved in **manual mode**: no AI, you write the C++.
- **Every fifth problem** is manual as well.
- The mode is set the first time the tool touches a problem. In manual mode, use
  `scribe run FILE --code my.cpp`.
- The log (`logs/log.jsonl`, or `$SCRIBE_HOME`) records topic, mode, attempts, verdicts,
  time and cause. `scribe stats` compares your manual-mode results month by month.

## Proof that it stays faithful

`faithfulness/` holds 21 small original problems. Each one has a **correct**, a **subtly
wrong** and a **vague** approach.

```bash
python3 -m faithfulness.selfcheck      # no AI: proves each wrong approach really fails when transcribed faithfully
python3 -m faithfulness.run --jobs 4   # through your agent; writes faithfulness/REPORT.md
```

A case passes when the correct steps pass every test, the wrong steps still fail in the
intended way (wrong answer, or time limit for the four "too slow" ones), and the vague steps
get a question. Every silent fix is listed: a wrong approach that passes, or a vague one that
got code. Tests are never loosened to make a run pass. `faithfulness/REPORT.md` is the latest
run. Results vary between runs, so run it more than once.

## Safety: this is NOT a secure sandbox

Generated programs run in a temp folder with CPU-time, wall-time and address-space limits
(`setrlimit`). They still run **as you**, with your files and your network. These limits are
there to catch a slow or memory-hungry solution, not to contain hostile code. Only run code
you would be willing to run by hand.

## Not in this repo

No statements or test data from Codeforces or any other judge, and no scraping. Every problem
here is original. Your own problems, logs and generated code are gitignored.

## Tests

```bash
python3 -m unittest discover -s tests -t .   # uses a fake agent, so no AI needed
```

## Licence

MIT
