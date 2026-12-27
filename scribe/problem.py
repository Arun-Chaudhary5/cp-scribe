"""Problem files (TOML) and the one view of them the translator is allowed to see."""
import hashlib
import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

TEMPLATE = '''# cp-scribe problem file. Only input_format, output_format and the step lists
# below are ever sent to the translator. Everything else stays on your machine.
name = "{name}"
topic = "{topic}"
time_limit = 1.0      # seconds
memory_limit = 256    # MB
# float_tolerance = 1e-6  # uncomment for real-number answers (absolute or relative)

statement = """
"""

input_format = """
"""

output_format = """
"""

constraints = """
"""

# Your approach, one entry per numbered step. Name every type and container you want.
steps = [
  "",
]

[[samples]]
input = """
"""
output = """
"""

# Optional, for `scribe stress`. Described in words, translated under the same rules.
# The generator gets one integer seed as argv[1] and must use only it for randomness.
[stress]
generator = [
]
brute = [
]
'''


@dataclass
class Problem:
    path: Path
    name: str
    topic: str
    time_limit: float
    memory_limit: int
    statement: str
    input_format: str
    output_format: str
    constraints: str
    samples: list = field(default_factory=list)
    steps: list = field(default_factory=list)
    generator: list = field(default_factory=list)
    brute: list = field(default_factory=list)
    float_tolerance: float | None = None

    @property
    def work_dir(self) -> Path:
        """Where generated code and break inputs for this problem live."""
        return self.path.parent / ".scribe" / self.path.stem

    def steps_hash(self, steps=None) -> str:
        return hashlib.sha256("\n".join(steps or self.steps).encode()).hexdigest()[:16]


def load(path) -> Problem:
    path = Path(path)
    d = tomllib.loads(path.read_text())
    stress = d.get("stress", {})
    float_tolerance = d.get("float_tolerance")
    if float_tolerance is not None:
        if isinstance(float_tolerance, bool) or not isinstance(float_tolerance, (int, float)) \
                or not math.isfinite(float_tolerance) or float_tolerance <= 0:
            raise ValueError(f"{path}: float_tolerance must be a positive number")
        float_tolerance = float(float_tolerance)
    p = Problem(
        path=path,
        name=d.get("name", path.stem),
        topic=d.get("topic", "").strip(),
        time_limit=float(d.get("time_limit", 1.0)),
        memory_limit=int(d.get("memory_limit", 256)),
        statement=d.get("statement", ""),
        input_format=d.get("input_format", "").strip(),
        output_format=d.get("output_format", "").strip(),
        constraints=d.get("constraints", ""),
        samples=d.get("samples", []),
        steps=[s.strip() for s in d.get("steps", []) if s.strip()],  # see check below
        generator=[s.strip() for s in stress.get("generator", []) if s.strip()],
        brute=[s.strip() for s in stress.get("brute", []) if s.strip()],
        float_tolerance=float_tolerance,
    )
    if any("steps" in s for s in p.samples):
        raise ValueError(f"{path}: 'steps' is inside a [[samples]] table; move it above [[samples]]")
    if not p.topic:
        raise ValueError(f"{path}: topic is empty")
    return p


def translator_view(input_format: str, output_format: str, steps: list) -> str:
    """The ONLY problem text that may reach the translator. Takes the three allowed
    fields explicitly so nothing else (statement, name, constraints, samples) can slip in."""
    numbered = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    return (
        f"INPUT FORMAT:\n{input_format}\n\n"
        f"OUTPUT FORMAT:\n{output_format}\n\n"
        f"STEPS:\n{numbered}\n"
    )


def view_for(p: Problem, which: str = "solution") -> str:
    if which == "solution":
        return translator_view(p.input_format, p.output_format, p.steps)
    if which == "brute":
        return translator_view(p.input_format, p.output_format, p.brute)
    if which == "generator":
        return translator_view(
            "One integer seed, given as the first command-line argument (argv[1]). Nothing on stdin.",
            "Print one input in exactly this format:\n" + p.input_format,
            p.generator,
        )
    raise ValueError(which)


def steps_for(p: Problem, which: str) -> list:
    return {"solution": p.steps, "brute": p.brute, "generator": p.generator}[which]
