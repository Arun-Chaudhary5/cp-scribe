"""Unit tests. No real AI: agent.ask is replaced by a fake. Run: python3 -m unittest -v"""
import os
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

TMP = tempfile.mkdtemp(prefix="scribe-test-")
os.environ["SCRIBE_HOME"] = TMP  # keep test logs out of the real log

from scribe import agent, build, journal, judge, problem, stress, translate  # noqa: E402

SECRET = "ZEBRA-STATEMENT-7731"

PROBLEM = textwrap.dedent(f'''
    name = "SECRET-NAME-{SECRET}"
    topic = "{{topic}}"
    time_limit = 1.0
    memory_limit = 256
    statement = "{SECRET} statement"
    input_format = "One integer n."
    output_format = "One integer."
    constraints = "{SECRET} 1 <= n <= 10"
    steps = ["Read n as an int.", "Print n*2."]
    [[samples]]
    input = "3\\n"
    output = "6\\n"
    [stress]
    generator = ["Seed std::mt19937 with argv[1] and print one int in [1, 10]."]
    brute = ["Read n as an int.", "Print n+n."]
''')

GOOD = "```cpp\n#include <iostream>\nusing namespace std;\nint main() {\n// step 1\nint n; cin >> n;\n// step 2\ncout << n*2 << endl;\nreturn 0;\n}\n```"


def make(topic="math", name=None):
    d = Path(tempfile.mkdtemp(dir=TMP))
    f = d / f"{name or 'p'}.toml"
    f.write_text(PROBLEM.replace("{topic}", topic))
    return f


def cpp(body):
    return "#include <bits/stdc++.h>\nusing namespace std;\nint main(int argc, char** argv) {\n" + body + "\nreturn 0;\n}\n"


class TranslatorSeesOnlyAllowedFields(unittest.TestCase):
    def test_view_has_no_statement_name_constraints_samples(self):
        p = problem.load(make())
        for which in ("solution", "brute", "generator"):
            v = problem.view_for(p, which)
            self.assertNotIn(SECRET, v)
            self.assertNotIn("SECRET-NAME", v)
            self.assertNotIn("6\n", v.split("STEPS:")[0].replace("One integer.", ""))

    def test_everything_sent_to_agent_is_clean(self):
        sent = []
        fake = lambda system, task, cmd=None: sent.append(system + task) or GOOD
        p = problem.load(make())
        with mock.patch.object(agent, "ask", fake):
            translate.gap_check(problem.view_for(p))
            build.get_code(p)
        self.assertTrue(sent)
        for s in sent:
            self.assertNotIn(SECRET, s)


class Replies(unittest.TestCase):
    def test_question_wins_over_code(self):
        r = translate.parse_reply("QUESTION: int or long long?\n" + GOOD)
        self.assertIsNone(r.code)
        self.assertEqual(r.questions, ["int or long long?"])

    def test_code(self):
        self.assertIn("cin >> n", translate.parse_reply(GOOD).code)

    def test_neither_is_treated_as_a_stop(self):
        self.assertTrue(translate.parse_reply("Sure, here you go").questions)


class Blocks(unittest.TestCase):
    def test_clean(self):
        self.assertTrue(translate.check_blocks(translate.parse_reply(GOOD).code, 2).ok)

    def test_flags_unlabeled_unknown_missing(self):
        code = "#include <cstdio>\nint helper(){return 1;}\nint main() {\n// step 1\nint n;\n// step 9\nn++;\n}\n"
        r = translate.check_blocks(code, 2)
        self.assertEqual([n for n, _ in r.unlabeled], [2])
        self.assertEqual(r.unknown, [9])
        self.assertEqual(r.missing, [2])


class Judge(unittest.TestCase):
    def v(self, body, stdin="", want="", tl=1.0):
        c = judge.compile_cpp(cpp(body))
        try:
            return judge.verdict(c.binary, stdin, want, tl, 256) if c.ok else judge.CE
        finally:
            c.tmp.cleanup()

    def test_verdicts(self):
        self.assertEqual(self.v("int n; cin>>n; cout<<n*2;", "3", "6"), judge.AC)
        self.assertEqual(self.v("int n; cin>>n; cout<<n*3;", "3", "6"), judge.WA)
        self.assertEqual(self.v("volatile long long x=0; while(true) x++;", tl=0.5), judge.TLE)
        self.assertEqual(self.v("abort();"), judge.RE)
        self.assertEqual(self.v("int x = ;"), judge.CE)

    def test_memory_limit(self):
        self.assertEqual(self.v("size_t n; cin>>n; vector<char> v(n<<20, 1); cout << accumulate(v.begin(), v.end(), 0LL);", "2048"), judge.RE)

    def test_samples(self):
        self.assertEqual(judge.run_samples(cpp("int n; cin>>n; cout<<n*2;"),
                                           [{"input": "3\n", "output": "6\n"}], 1.0, 256), [judge.AC])

    def test_float_tolerance(self):
        # Within absolute tolerance, and within relative tolerance for large values.
        self.assertTrue(judge.same_output("0.3333334", "0.3333333", 1e-6))
        self.assertTrue(judge.same_output("1000000.5", "1000000.0", 1e-6))
        # Outside tolerance stays wrong, and the default remains exact.
        self.assertFalse(judge.same_output("0.33334", "0.33333", 1e-6))
        self.assertFalse(judge.same_output("0.3333334", "0.3333333"))
        # Non-numeric tokens still compare exactly; token counts must match.
        self.assertTrue(judge.same_output("yes 1.0000001", "yes 1.0", 1e-6))
        self.assertFalse(judge.same_output("no 1.0", "yes 1.0", 1e-6))
        self.assertFalse(judge.same_output("1.0 2.0", "1.0", 1e-6))

    def test_float_tolerance_problem_file(self):
        f = make()
        self.assertIsNone(problem.load(f).float_tolerance)
        f.write_text(f.read_text().replace("memory_limit = 256",
                                           "memory_limit = 256\nfloat_tolerance = 1e-6"))
        self.assertEqual(problem.load(f).float_tolerance, 1e-6)
        f.write_text(f.read_text().replace("float_tolerance = 1e-6", "float_tolerance = 0"))
        with self.assertRaises(ValueError):
            problem.load(f)


class Journal(unittest.TestCase):
    def setUp(self):
        (Path(TMP) / "log.jsonl").unlink(missing_ok=True)

    def test_new_topic_and_every_fifth_are_manual(self):
        modes = [journal.register(problem.load(make("dp" if i == 0 else "graphs" if i == 1 else "dp")))["mode"]
                 for i in range(6)]
        # 1: new topic dp, 2: new topic graphs, 3,4: assisted, 5: fifth, 6: assisted
        self.assertEqual(modes, ["manual", "manual", "assisted", "assisted", "manual", "assisted"])

    def test_record_before_editing_steps(self):
        f = make("dp"); journal.register(problem.load(make("dp")))  # make dp not new
        p = problem.load(f); journal.register(p)
        journal.add("attempt", f, source="judge", verdict=judge.WA, steps_hash=p.steps_hash())
        self.assertIsNone(journal.blocking_failure(p))            # same steps: fine
        f.write_text(f.read_text().replace("Print n*2.", "Print n*2+0."))
        p2 = problem.load(f)
        self.assertIsNotNone(journal.blocking_failure(p2))        # edited: blocked
        with mock.patch.object(agent, "ask", lambda *a, **k: GOOD):
            with self.assertRaises(build.Blocked):
                build.get_code(p2)
        journal.add("record", f, input="5", step=2, cause="wrong-idea", steps_hash=p.steps_hash())
        self.assertIsNone(journal.blocking_failure(p2))

    def test_stats_manual_only(self):
        f = make("geometry"); p = problem.load(f); journal.register(p)
        journal.add("attempt", f, source="judge", verdict=judge.WA, steps_hash="x")
        journal.add("record", f, input="1", step=1, cause="missed-case", steps_hash="x")
        journal.add("attempt", f, source="judge", verdict=judge.AC, steps_hash="y")
        (m,) = journal.stats().values()
        self.assertEqual((m["problems"], m["solved"], m["attempts"]), (1, 1, [2]))
        self.assertEqual(dict(m["causes"]), {"missed-case": 1})


class Build(unittest.TestCase):
    def setUp(self):
        (Path(TMP) / "log.jsonl").unlink(missing_ok=True)

    def test_cached_question_and_manual(self):
        journal.register(problem.load(make("math")))  # so "math" is not a new topic
        p = problem.load(make("math")); journal.register(p)
        calls = []
        with mock.patch.object(agent, "ask", lambda *a, **k: calls.append(1) or GOOD):
            self.assertIsNotNone(build.get_code(p))
            build.get_code(p)
        self.assertEqual(len(calls), 1)
        q = problem.load(make("math")); journal.register(q)
        with mock.patch.object(agent, "ask", lambda *a, **k: "QUESTION: which type?"):
            self.assertIsNone(build.get_code(q))
        m = problem.load(make("brand-new-topic")); journal.register(m)
        with self.assertRaises(build.Blocked):
            build.get_code(m)

    def test_syntax_fix_shows_diff(self):
        journal.register(problem.load(make("math")))
        p = problem.load(make("math")); journal.register(p)
        broken = GOOD.replace("int n; cin", "int n cin")
        replies = iter([broken, GOOD])
        with mock.patch.object(agent, "ask", lambda *a, **k: next(replies)):
            code = build.get_code(p)
        self.assertIn("int n; cin", code)
        fixes = [e for e in journal.events() if e["kind"] == "syntax_fix"]
        self.assertIn("-int n cin", fixes[0]["diff"])


class Stress(unittest.TestCase):
    GEN = cpp("mt19937 r(atoi(argv[1])); cout << r() % 20 + 1 << endl;")
    BRUTE = cpp("int n; cin>>n; long long s=0; for(int i=1;i<=n;i++) s+=i; cout<<s;")

    def test_finds_break_and_saves_input(self):
        wrong = cpp("int n; cin>>n; cout << (n < 15 ? n*(n+1)/2 : 0);")
        out = Path(tempfile.mkdtemp(dir=TMP))
        r = stress.run(wrong, self.BRUTE, self.GEN, 1.0, 256, out, seed=1, runs=300)
        self.assertEqual(r["result"], "differ")
        self.assertGreaterEqual(int(Path(r["input"]).read_text()), 15)
        again = stress.run(wrong, self.BRUTE, self.GEN, 1.0, 256, out, seed=1, runs=300)
        self.assertEqual(again["seed"], r["seed"])  # reproducible

    def test_correct_passes_and_bad_generator_rejected(self):
        right = cpp("long long n; cin>>n; cout << n*(n+1)/2;")
        out = Path(tempfile.mkdtemp(dir=TMP))
        self.assertEqual(stress.run(right, self.BRUTE, self.GEN, 1.0, 256, out, runs=50)["result"], "passed")
        bad = cpp("cout << random_device{}() % 20 + 1;")
        self.assertIn("reproducible", stress.run(right, self.BRUTE, bad, 1.0, 256, out)["message"])


class Agent(unittest.TestCase):
    def test_pipe_with_system_file(self):
        out = agent.ask("SYS", "TASK", cmd='sh -c "cat {system_file} -"')
        self.assertEqual(out, "SYSTASK")

    def test_pipe_without_system_file(self):
        self.assertEqual(agent.ask("SYS", "TASK", cmd="cat"), "SYS\n\nTASK")


if __name__ == "__main__":
    unittest.main()
