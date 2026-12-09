"""Every Rosetta Code solution in rosetta/solutions/ prints exactly what its plain-Python answer prints.
Slow (a few use `trawl fast`, which needs a C compiler, and the Python answers do long searches): --all only."""
import os
import subprocess
import sys
import time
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


# Quick ones, run every time.

def _check():
    sys.path.insert(0, str(ROOT / "rosetta"))
    try:
        import check
    finally:
        sys.path.pop(0)
    return check


@pytest.mark.parametrize("name", ["Digital_root", "Möbius_function"])
def test_quick_solutions_verify(name):
    done = subprocess.run([sys.executable, str(ROOT / "rosetta" / "check.py"), name], capture_output=True,
                          text=True, encoding="utf-8", timeout=120,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.startswith(f"ok    {name}")


def _prints(text):
    return [sys.executable, "-c", f"import sys; sys.stdout.write({text!r})"]


def test_check_ignores_only_trailing_spaces_and_final_blank_lines():
    run = _check().run
    assert run(_prints("1 \n2  \n\n")) == run(_prints("1\n2\n")) == "1\n2"
    assert run(_prints("1\n\n2\n")) != run(_prints("1\n2\n"))  # a blank line in the middle counts
    assert run(_prints("1\n \n")) == "1"  # a last line of only spaces is a blank line too
    assert run(_prints("1\t\n")) != run(_prints("1\n"))  # a trailing tab counts
    assert run(_prints("1 2\n")) != run(_prints("1  2\n"))  # and inner spacing


def test_check_reads_utf8_from_the_answer_scripts():
    assert _check().run([sys.executable, "-I", "-X", "utf8", "-c", "print('Möbius …')"]) == "Möbius …"


def test_check_timeout_stops_a_program_that_keeps_the_pipes_open():
    # Like `trawl fast`: the child waits on a grandchild (the compiled program) that holds stdout.
    script = "import subprocess, sys; print(1, flush=True); subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'])"
    start = time.monotonic()
    with pytest.raises(RuntimeError, match="no answer after 2 s"):
        _check().run([sys.executable, "-c", script], timeout=2)
    # Under 8 s means the whole group was stopped at the timeout; a missed grandchild would add the 10 s cleanup wait.
    assert time.monotonic() - start < 8, "the grandchild outlived the timeout"
