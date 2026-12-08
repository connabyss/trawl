"""docs/CONFORMANCE.md, run for real: every program in it, on both engines, must print exactly its expected output.

The page is the test. Each case is a `trawl` block, then an `output` block, an `error` block, or both
(the rules for reading them are at the top of docs/CONFORMANCE.md).
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).parent.parent
PAGE = ROOT / "docs" / "CONFORMANCE.md"
HAVE_CC = bool(os.environ.get("CC") or any(shutil.which(c) for c in ("gcc", "clang", "cc")))
needs_cc = pytest.mark.skipif(not HAVE_CC, reason="no C compiler (install gcc or clang)")
CASE = re.compile(r"^## (T\d+)\. ", re.M)
BLOCK = re.compile(r"^```(trawl|output|error)\n(.*?)^```$", re.M | re.S)


def cases():
    text = PAGE.read_text(encoding="utf-8")
    heads = list(CASE.finditer(text))
    out = []
    for h, nxt in zip(heads, heads[1:] + [None]):
        body = text[h.end():nxt.start() if nxt else len(text)]
        blocks = {}
        for m in BLOCK.finditer(body):
            assert m.group(1) not in blocks, f"{h.group(1)} has two `{m.group(1)}` blocks"
            blocks[m.group(1)] = m.group(2)
        assert "trawl" in blocks, f"{h.group(1)} has no trawl block"
        assert "output" in blocks or "error" in blocks, f"{h.group(1)} has no output or error block"
        out.append((h.group(1), blocks))
    return out


CASES = cases()


def test_the_page_has_its_cases():
    ids = [c[0] for c in CASES]
    assert len(ids) >= 30
    assert ids == [f"T{i:02d}" for i in range(1, len(ids) + 1)], "cases are numbered T01, T02, ... in order"


def run_case(cmd, blocks, tmp_path):
    (tmp_path / "program.trawl").write_text(blocks["trawl"], encoding="utf-8", newline="\n")
    # this checkout's trawl, even when it isn't installed (Bite runs the tests on a copy of the code)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT.resolve())] + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else [])))
    r = subprocess.run([sys.executable, "-m", "trawl", cmd, "program.trawl"], cwd=tmp_path, env=env, capture_output=True, timeout=600)
    stdout, stderr = r.stdout.decode("utf-8"), r.stderr.decode("utf-8").replace("\r\n", "\n")
    if "error" in blocks:
        assert r.returncode != 0, f"it should have stopped with an error, but printed {stdout!r}"
        assert stderr.strip().splitlines()[-1] == blocks["error"].rstrip("\n")
        want = blocks.get("output", "\n")[:-1]  # a stopped program prints no final newline
    else:
        assert r.returncode == 0, stderr
        want = blocks["output"]
    assert stdout.replace("\r\n", "\n") == want


@pytest.mark.parametrize("cid,blocks", CASES, ids=[c[0] for c in CASES])
def test_interpreter(cid, blocks, tmp_path):
    run_case("run", blocks, tmp_path)


@needs_cc
@pytest.mark.parametrize("cid,blocks", CASES, ids=[c[0] for c in CASES])
def test_native(cid, blocks, tmp_path):
    run_case("fast", blocks, tmp_path)


def test_the_grammar_lists_every_built_in_word():
    from trawl.lang import BUILTINS
    text = (ROOT / "docs" / "grammar.ebnf").read_text(encoding="utf-8")
    rule = re.search(r"^built in\s*=(.*?) ;$", text, re.M | re.S).group(1)
    structure = re.search(r"^structure\s*=(.*?) ;$", text, re.M | re.S).group(1)
    names = set(re.findall(r'"([^"]+)"', rule + structure))
    assert names == set(BUILTINS)
