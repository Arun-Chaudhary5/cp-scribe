# Contributing to cp-scribe

Thanks for wanting to help. Any improvement is welcome: a typo fix, a new test case, a new
feature or a bug report.

## Setup

```bash
git clone https://github.com/<you>/cp-scribe.git
cd cp-scribe
python3 -m pip install -e .
python3 -m unittest discover -s tests -t .
python3 -m faithfulness.selfcheck
```

You need Python 3.11+ and g++. You need no AI for the unit tests or the self-check.

## Making a change

1. Create a branch: `git switch -c your-name/short-topic`.
2. Keep the change focused: one idea per pull request.
3. Add a test for any new logic.
4. Run both checks above before you push.
5. Open a pull request that explains what changed and why. Screenshots or terminal output help.

## Code style

- Standard library only. A new dependency needs a strong reason, given in the pull request.
- Small functions, plain names, and a comment only where the *why* isn't obvious.
- Code that touches what the translator sees goes through `problem.translator_view()`. Nothing
  else may build the packet.

## Adding a faithfulness case

Add an entry to `faithfulness/cases.py` with a statement, the formats, a Python reference
`solve`, tests, and three step lists: `correct`, `wrong` (with `expect`: `"wrong answer"` or
`"time limit"`) and `vague`. Give a wrong-answer case a `wrong_py` mirror, and give a
time-limit case a big test, plus a naive C++ entry in `faithfulness/selfcheck.py`.
`selfcheck` must report it `ok` before the case counts.

Problems must be **original**. Don't copy statements or tests from any judge.

## The two rules

- Never loosen a faithfulness test to make a run pass. Report the failure instead.
- Never send the translator more than the input format, the output format and the steps.

## Reporting bugs

Open an issue with:

- what you ran,
- what you expected,
- what happened,
- and your OS, Python and g++ versions.

Leave out any API keys and personal logs.
