"""Every Rosetta Code solution in rosetta/solutions/ prints exactly what its plain-Python answer prints.
Slow (a few use `trawl fast`, which needs a C compiler, and the Python answers do long searches): --all only."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NAMES = sorted(p.stem for p in (ROOT / "rosetta" / "solutions").glob("*.trawl"))


@pytest.mark.slow
@pytest.mark.parametrize("name", NAMES)
def test_rosetta_solution(name):
    done = subprocess.run([sys.executable, str(ROOT / "rosetta" / "check.py"), name], capture_output=True,
                          text=True, encoding="utf-8", timeout=900,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stdout + done.stderr


def test_every_solution_has_its_pair():
    folder = ROOT / "rosetta" / "solutions"
    assert NAMES, "no solutions found"
    for name in NAMES:
        md = folder / f"{name}.md"
        assert md.exists() and (folder / f"{name}.py").exists(), name
        assert md.read_text(encoding="utf-8").startswith("<!-- task: "), f"{name}.md must start with its task line"
