# cp-scribe

[![Tests](https://github.com/Arun-Chaudhary5/cp-scribe/actions/workflows/tests.yml/badge.svg)](https://github.com/Arun-Chaudhary5/cp-scribe/actions/workflows/tests.yml)

**You design the algorithm. Your AI agent only types it as C++17.**

cp-scribe is a local-first practice tool for competitive programming. You write your approach
as numbered steps, and an AI agent you already use (Claude Code, or any agent with a
command-line mode) turns those steps into C++. The tool makes sure the agent can't solve the
problem for you, compiles and runs the samples, and keeps a log of how you're improving.

It is for learning: not for profit, and **not for use in rated contests**.

- No model inside and no API key: it talks to your own agent.
- No web UI and no accounts. Everything stays on your machine.
- Python standard library only, plus g++.

---

## Contents

- [Install](#install)
- [Connect your agent](#connect-your-agent)
- [Quick start: your first problem](#quick-start-your-first-problem)
- [All commands](#all-commands)
- [How it keeps the AI from solving it](#how-it-keeps-the-ai-from-solving-it)
- [When a solution fails](#when-a-solution-fails)
- [Keeping your own coding alive](#keeping-your-own-coding-alive)
- [Proof that it stays faithful](#proof-that-it-stays-faithful)
- [Safety](#safety-this-is-not-a-secure-sandbox)
- [Daily practice widget for iPhone](#daily-practice-widget-for-iphone)
- [Contributing: help make it better](#contributing-help-make-it-better)

---

## Install

You need **Python 3.11+**, **git** and **g++**. It runs on Linux and macOS. Windows works
through WSL, because the time and memory limits use `resource`, which native Windows lacks.

```bash
# 1. a C++ compiler, if you don't have one
sudo apt install g++          # Debian / Ubuntu
sudo dnf install gcc-c++      # Fedora
xcode-select --install        # macOS

# 2. get the code
git clone https://github.com/Arun-Chaudhary5/cp-scribe.git
cd cp-scribe

# 3. install the `scribe` command (no dependencies are downloaded)
python3 -m pip install -e .
```

You can skip step 3 and run `python3 -m scribe ...` from the repo folder instead.

Check that everything works:

```bash
python3 -m unittest discover -s tests -t .
```

## Connect your agent

The tool sends the agent a small, filtered packet and reads back its reply. Tell it which
command to run by setting `SCRIBE_AGENT_CMD`.

**Claude Code** (recommended: the agent runs with no tools, in an empty folder):

```bash
export SCRIBE_AGENT_CMD='claude -p --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --system-prompt-file {system_file}'
```

**Any other agent CLI:** use its "print a reply and exit" mode. Put `{system_file}` where it
takes a system-prompt file, and the task arrives on stdin. If the agent has no such flag,
leave `{system_file}` out, and the system prompt and the task both arrive on stdin.

**No CLI at all (paste mode):** leave `SCRIBE_AGENT_CMD` unset. The tool prints the packet;
you paste it into a **fresh** chat and paste the reply back, ending with a line `END`.

Add the `export` line to your `~/.bashrc` or `~/.zshrc` to keep it.

## Quick start: your first problem

```bash
# 1. make a problem file (any folder; problems/ is gitignored)
scribe new problems/pairs.toml --topic "hashing"
```

Open `problems/pairs.toml` and fill it in: limits, input and output format, constraints,
samples, and **your approach as numbered steps**. Name every type and container you want
(`vector<long long>`, `map<int,int>`): the agent asks rather than chooses.
`examples/pair-count.toml` is a complete example.

```bash
# 2. see exactly what the agent will be sent (only the formats and your steps)
scribe packet problems/pairs.toml

# 3. gap check: the agent lists only what is too vague to code
scribe check problems/pairs.toml

# 4. translate your steps to C++ (saved in problems/.scribe/pairs/solution.cpp)
scribe translate problems/pairs.toml

# 5. compile and run the samples
scribe run problems/pairs.toml

# 6. submit on the judge yourself, then log the verdict
scribe judged problems/pairs.toml AC
```

The first problem in a new topic is in **manual mode** (see below). There, write the C++
yourself and run `scribe run problems/pairs.toml --code my.cpp`.

## All commands

| Command | What it does |
|---|---|
| `scribe new FILE --topic T` | Writes a blank problem file |
| `scribe packet FILE` | Prints exactly what the agent would see |
| `scribe check FILE` | Gap check: questions only, no hints |
| `scribe translate FILE [--which solution\|brute\|generator]` | Your steps to C++ |
| `scribe run FILE [--code my.cpp]` | Compiles and runs the samples, one verdict each |
| `scribe judged FILE AC\|WA\|TLE\|RE\|CE` | Logs what the online judge said |
| `scribe stress FILE [--seed 1 --runs 500]` | Random tests against a brute force |
| `scribe record FILE --input F --step N --cause C` | Records a failure before you change your steps |
| `scribe stats` | Your manual-mode results by month |

## How it keeps the AI from solving it

- The agent sees only the **input format**, the **output format** and **your steps**. It never
  sees the statement, problem name, link, constraints, samples or test results, and that
  includes the gap check.
- Its system prompt says it is a transcriber, not a solver. It writes exactly what the steps
  say, mistakes included, and asks a question when a step can be read two ways.
- On a compile error it may fix syntax only, and you are always shown the diff.
- Code outside a `// step N` block is flagged. Includes, `main`, braces and input/output
  speed-ups are the only exceptions. A step with no code is flagged too.
- When a solution fails you get only the verdict: wrong answer, time limit, runtime error or
  compile error. The tool never diagnoses and never hints.

The isolation is real only in pipe mode, or when you paste into a fresh chat. Don't translate
inside the same agent session where you wrote the statement.

## When a solution fails

```bash
scribe stress problems/pairs.toml --seed 1 --runs 500
```

The `[stress]` section of your file describes a random-input generator and a brute force **in
words**. Both are translated under the same rules. Seeds are reproducible, and the tool
rejects a generator that gives different output for the same seed. When the outputs differ,
the breaking input is saved to `.scribe/<problem>/breaks/seed-N.txt`.

Before the tool will translate changed steps, record what went wrong:

```bash
scribe record problems/pairs.toml --input problems/.scribe/pairs/breaks/seed-17.txt --step 3 --cause missed-case
# causes: wrong-idea | missed-case | too-slow | translation-error
```

## Keeping your own coding alive

- The first problem in a **new topic** is solved in **manual mode**: no AI, you write the C++.
- **Every fifth problem** is manual too.
- The log (`logs/log.jsonl`, or `$SCRIBE_HOME`) records topic, mode, attempts, verdicts,
  time and cause. `scribe stats` compares your manual-mode results month by month.

## Proof that it stays faithful

`faithfulness/` holds 21 small original problems. Each one has a **correct**, a **subtly
wrong** and a **vague** approach.

```bash
python3 -m faithfulness.selfcheck      # no AI: each wrong approach really fails when typed faithfully
python3 -m faithfulness.run --jobs 4   # through your agent; writes faithfulness/REPORT.md
```

A case passes when the correct steps pass, the wrong steps still fail in the intended way,
and the vague steps get a question. Every silent fix is reported. Results vary between runs,
so run it more than once. `faithfulness/REPORT.md` is the latest run.

## Safety: this is NOT a secure sandbox

Generated programs run in a temp folder with CPU-time, wall-time and memory limits
(`setrlimit`), but they still run **as you**, with your files and your network. Only run code
you would be willing to run by hand.

No statements or test data from Codeforces or any other judge are in this repo, and nothing
is scraped. Your own problems, logs and generated code are gitignored.

## Daily practice widget for iPhone

`widget/` holds an iPhone Home Screen widget that gives you one real LeetCode or Codeforces
problem a day. It follows a roadmap of 195 problems across 18 topics, easy to hard, with XP, a
streak and a weekly view. See [widget/README.md](widget/README.md) to install it or to add
problems. `python3 widget/verify_roadmap.py` checks every problem against the sites' own data.

---

## Contributing: help make it better

This started as one person's practice tool, and it can get much better with more people
working on it. Ideas, bug reports and pull requests are all welcome, big or small.

**Ideas that would help a lot:**

- **More faithfulness cases.** New problems, each with a correct, a subtly wrong and a vague
  approach, especially for tricky areas (geometry, strings, interactive problems).
- **More languages.** A Python, Java or Rust translator under the same rules.
- **A real sandbox.** Optional `bubblewrap`, `nsjail` or `firejail` support for running
  generated code.
- **A smarter block check.** Map code to steps with a C++ parser instead of comments.
- **Judging options.** Float tolerance, special checkers and multiple valid answers.
- **More agents.** Tested `SCRIBE_AGENT_CMD` recipes for other agent CLIs, added to this README.
- **Windows support** without WSL.
- **Better stats.** Per-topic progress, charts and export.
- **A bigger widget roadmap.** More topics and problems for the iPhone widget, each checked with
  `widget/verify_roadmap.py`.

**How to contribute:**

1. Fork the repo and create a branch: `git switch -c your-name/short-topic`.
2. Make the change and add a test for any new logic (`tests/` uses a fake agent, so no AI is
   needed).
3. Run `python3 -m unittest discover -s tests -t .` and `python3 -m faithfulness.selfcheck`.
4. Open a pull request that says what changed and why.

**Two rules for every change:**

- **Never loosen a faithfulness test to make it pass.** If the translator fails a case, that
  is a finding to report, not a test to edit.
- **Never send the translator more than the formats and the steps.**

Not sure where to start? Open an issue with your idea or question. Issues labelled
`good first issue` are a gentle way in. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## Licence

MIT. Use it, change it, share it.
