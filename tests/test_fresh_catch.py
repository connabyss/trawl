"""Offline checks for .github/fresh_catch.py (the nightly Fresh Catch): a made-up OEIS, no network.
Runs under pytest or on its own (python3 tests/test_fresh_catch.py)."""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("fresh_catch", ROOT / ".github" / "fresh_catch.py")
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)
fc.POOL = 12  # a real night looks at 60 fresh candidates; 12 keeps these tests quick

TINY = "# comment line\nA000027 ,1,2,3,4,5,6,7,8,9,10,11,12,\nA000045 ,0,1,1,2,3,5,8,13,21,34,55,\n"


def tiny():
    o = fc.Oeis(TINY)
    o.sha256 = "ab" * 32
    return o


def test_find_matches_anywhere_in_an_entry_and_names_it():
    o = tiny()
    assert o.count == 2
    assert o.find([2, 3, 5, 8]) == "A000045"
    assert o.find([5, 6, 7]) == "A000027"
    assert o.find([3, 5, 9]) is None
    # whole terms only: 1,3 is not inside 21,34
    assert o.find([1, 34, 55]) is None


def test_fresh_rejects_any_8_in_a_row_from_the_oeis():
    o = tiny()
    inside = [100, 200] + [1, 2, 3, 4, 5, 6, 7, 8] + [500] * 10
    assert not o.fresh(inside)
    assert o.fresh([1, 2, 3, 4, 5, 6, 7, 99, 100, 101])  # only 7 in a row


def test_closest_is_the_longest_start_the_oeis_has():
    o = tiny()
    assert o.closest([1, 2, 3, 4, 9, 13]) == (4, "A000027")
    assert o.closest([0, 1, 1, 2, 3, 5, 9]) == (6, "A000045")
    assert o.closest([0, 1, 1, 2, 3, 5]) == (6, "A000045")  # never claims more terms than it has
    assert o.closest([7, 70, 700]) == (0, None)


def test_dull_sequences_are_thrown_back():
    assert fc.dull([1, 2, 3, 4, 9, 17, 30])               # starts by counting
    assert fc.dull([5, 7, 9, 11, 13, 15, 17, 19])          # straight line
    assert fc.dull([2, 9, 11, 14, 16, 19, 21, 24, 26, 29])  # settles into a 2-step stride
    assert fc.dull([2, 3, 3, 5, 8, 13, 21, 34])            # repeats
    assert not fc.dull([5, 15, 27, 28, 31, 39, 46, 49, 58, 67, 76, 85, 93, 104, 110, 125])


def test_a_night_is_reproducible_and_every_answer_key_prints_its_terms():
    o = tiny()
    a = fc.night(o, "2026-12-10")
    assert a == fc.night(o, "2026-12-10")
    assert len(a) == fc.KEEP
    assert sum(c["family"] == "river" for c in a) < fc.KEEP and sum(c["family"] == "net" for c in a) < fc.KEEP
    for c in a:
        assert fc.terms_of(c["code"]) == c["terms"]
        assert o.fresh(c["terms"]) and not fc.dull(c["terms"])


def test_main_writes_the_branch_and_skips_a_night_already_caught():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "s.txt").write_text(TINY, encoding="utf-8")
        old_check = fc.MIN_ENTRIES
        fc.MIN_ENTRIES = 1  # the real run refuses a cut-short file; the tiny one is fine here
        try:
            assert fc.main(["--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"]) == 0
            log = (d / "out" / "catches.jsonl").read_text(encoding="utf-8").splitlines()
            assert len(log) == fc.KEEP
            first = json.loads(log[0])
            key = (d / "out" / "catches" / f"{first['id']}.trawl").read_text(encoding="utf-8")
            assert fc.terms_of(key) == first["terms"]  # the header is comments, the file still runs
            page = (d / "out" / "README.md").read_text(encoding="utf-8")
            assert "## 2026-12-10" in page and f"catches/{first['id']}.trawl" in page
            assert "https://oeis.org/search?q=" in page and "never submitted to the OEIS" in page
            # same night again: nothing changes
            assert fc.main(["--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"]) == 0
            assert len((d / "out" / "catches.jsonl").read_text(encoding="utf-8").splitlines()) == fc.KEEP
            # next night: new catches, none repeating an old one
            assert fc.main(["--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-11"]) == 0
            rows = [json.loads(x) for x in (d / "out" / "catches.jsonl").read_text(encoding="utf-8").splitlines()]
            assert len(rows) == 2 * fc.KEEP
            assert len({tuple(r["terms"]) for r in rows}) == len(rows)
            assert page != (d / "out" / "README.md").read_text(encoding="utf-8")
        finally:
            fc.MIN_ENTRIES = old_check


def test_a_cut_short_oeis_file_means_no_catch():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "s.txt").write_text(TINY, encoding="utf-8")
        try:
            fc.main(["--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"])
        except SystemExit as e:
            assert "cut short" in str(e)
        else:
            raise AssertionError("a 2-entry OEIS file should be refused")
        assert not (d / "out" / "catches.jsonl").exists()


def test_the_workflow_only_ever_pushes_to_the_fresh_catch_branch():
    wf = (ROOT / ".github" / "workflows" / "fresh-catch.yml").read_text(encoding="utf-8")
    assert "HEAD:refs/heads/fresh-catch" in wf
    assert "refs/heads/main" not in wf
    assert "oeis.org/search" not in wf  # robots.txt asks robots to stay off /search
    assert "https://oeis.org/stripped.gz" in wf


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
