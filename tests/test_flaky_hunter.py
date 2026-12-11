"""Offline checks for .github/flaky_hunter.py: made-up JUnit XML and a fake GitHub, no network. Runs under pytest
or on its own (python3 tests/<this file>)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "flaky_hunter", Path(__file__).resolve().parent.parent / ".github" / "flaky_hunter.py")
fh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fh)

ID = "tests.test_cli::test_trace"


def junit(*cases):
    return f'<?xml version="1.0"?><testsuites><testsuite name="pytest">{"".join(cases)}</testsuite></testsuites>'


def case(name, inner="", classname="tests.test_cli"):
    return f'<testcase classname="{classname}" name="{name}" time="0.01">{inner}</testcase>'


PASS = case("test_trace", "<system-out>stack: [1, 2]</system-out>")
FAIL = case("test_trace", '<failure message="assert 2 == 3">E   assert 2 == 3</failure>')
STEADY = case("test_steady")


def test_outcomes_reads_pass_fail_skip_and_error():
    got = fh.outcomes(junit(PASS, case("test_skip", "<skipped/>"), case("test_err", '<error message="boom"/>')))
    assert got[ID] == ("passed", "--- system-out ---\nstack: [1, 2]")
    assert got["tests.test_cli::test_skip"][0] == "skipped"
    assert got["tests.test_cli::test_err"] == ("failed", "boom")


def test_a_failed_teardown_after_a_pass_still_counts_as_failed():
    got = fh.outcomes(junit(PASS, case("test_trace", '<error message="teardown broke"/>')))
    assert got[ID][0] == "failed"


def test_empty_capture_headers_are_dropped():
    out = "-" * 20 + " Captured Log " + "-" * 20 + "\n\n" + "-" * 20 + " Captured Out " + "-" * 20 + "\nseed 2\n"
    assert fh.tidy(out) == "Captured Out:\nseed 2"
    assert fh.tidy("-" * 20 + " Captured Err " + "-" * 20 + "\n") == ""


def test_only_a_test_that_both_passes_and_fails_is_flaky():
    runs = [fh.outcomes(junit(PASS, STEADY)), fh.outcomes(junit(FAIL, STEADY)), fh.outcomes(junit(PASS, STEADY))]
    [(tid, passes, fails, pass_log, fail_log)] = fh.flaky(runs)
    assert (tid, passes, fails) == (ID, 2, 1)
    assert "stack: [1, 2]" in pass_log and "assert 2 == 3" in fail_log


def test_always_failing_or_skipped_is_not_flaky():
    assert fh.flaky([fh.outcomes(junit(FAIL))] * 3) == []
    skip = case("test_trace", "<skipped/>")
    assert fh.flaky([fh.outcomes(junit(PASS)), fh.outcomes(junit(skip))]) == []


def test_a_log_with_backticks_cannot_close_its_own_block():
    block = fh.log_block("log", "before ```` after")
    assert block.count("`````") == 2


def test_long_logs_keep_their_end():
    block = fh.log_block("log", "x" * 10000 + "THE END")
    assert "THE END" in block and len(block) < fh.LOG_CHARS + 200


def test_the_issue_has_both_logs_the_marker_and_small_print():
    body = fh.issue_body(ID, 2, 1, "stack: [1, 2]", "assert 2 == 3", "https://github.com/x/y/actions/runs/7")
    assert body.startswith(fh.marker(ID)) and "stack: [1, 2]" in body and "assert 2 == 3" in body
    assert "passed 2 times and failed 1 time out of 3" in body and "actions/runs/7" in body
    assert fh.FOOTER.strip().startswith("<sub>") and fh.FOOTER.strip().endswith("</sub>")
    assert fh.title(ID) == f"Flaky test: {ID}"


FOUND = [(ID, 2, 1, "ok", "bad")]


def fake_github(monkeypatch, issues=()):
    calls = []
    monkeypatch.setattr(fh, "pages", lambda path: list(issues))

    def gh(*args, data=None):
        calls.append((args, data))
        return {"number": 99} if args == ("repos/x/y/issues",) else None
    monkeypatch.setattr(fh, "gh", gh)
    return calls


def bot_issue(tid, number=5, user=fh.BOT):
    return {"number": number, "user": {"login": user}, "body": fh.marker(tid) + "\nflaky"}


def test_a_new_flaky_test_gets_its_own_starter_issue(monkeypatch):
    calls = fake_github(monkeypatch)
    assert fh.report("x/y", FOUND, "", dry=False) == [(ID, "new", 99)]
    [(args, data)] = [(a, d) for a, d in calls if a == ("repos/x/y/issues",)]
    assert data["labels"] == [fh.LABEL, "good first issue"] and data["title"] == fh.title(ID)


def test_an_open_issue_for_the_same_test_gets_a_comment_not_a_twin(monkeypatch):
    calls = fake_github(monkeypatch, [bot_issue(ID)])
    assert fh.report("x/y", FOUND, "", dry=False) == [(ID, "update", 5)]
    assert not any(a == ("repos/x/y/issues",) for a, _ in calls)
    assert any(a == ("repos/x/y/issues/5/comments",) and "bad" in d["body"] for a, d in calls)


def test_a_marker_pasted_by_someone_else_is_not_our_issue(monkeypatch):
    fake_github(monkeypatch, [bot_issue(ID, user="mallory")])
    assert fh.report("x/y", FOUND, "", dry=False) == [(ID, "new", 99)]


def test_an_issue_whose_label_was_removed_still_counts(monkeypatch):
    paths = []
    fake_github(monkeypatch, [bot_issue(ID)])
    monkeypatch.setattr(fh, "pages", lambda path: paths.append(path) or [bot_issue(ID)])
    assert fh.report("x/y", FOUND, "", dry=False) == [(ID, "update", 5)]
    assert "labels=" not in paths[0]


def test_at_most_three_new_issues_a_night(monkeypatch):
    fake_github(monkeypatch)
    many = [(f"tests.t::test_{i}", 1, 1, "ok", "bad") for i in range(5)]
    assert [w for _, w, _ in fh.report("x/y", many, "", dry=False)] == ["new"] * 3 + ["skip"] * 2


def test_a_dry_run_writes_nothing(monkeypatch):
    calls = fake_github(monkeypatch)
    assert fh.report("x/y", FOUND, "", dry=True) == [(ID, "new", None)]
    assert calls == []


def test_fewer_than_two_runs_reports_nothing(monkeypatch, tmp_path):
    calls = fake_github(monkeypatch)
    (tmp_path / "1.xml").write_text(junit(FAIL), encoding="utf-8")
    assert fh.main([str(tmp_path / "1.xml"), str(tmp_path / "missing.xml")]) == 0
    assert calls == []


def test_the_off_switch(monkeypatch, tmp_path):
    calls = fake_github(monkeypatch)
    for i, c in enumerate((PASS, FAIL)):
        (tmp_path / f"{i}.xml").write_text(junit(c), encoding="utf-8")
    monkeypatch.setenv("FLAKY_HUNTER_OFF", "true")
    assert fh.main([str(tmp_path / "0.xml"), str(tmp_path / "1.xml")]) == 0
    assert calls == []


class _Patch:
    """Just enough of pytest's monkeypatch and tmp_path for running this file on its own."""
    def __init__(self):
        self.undo, self.env = [], {}

    def setattr(self, obj, name, value):
        self.undo.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)

    def setenv(self, name, value):
        import os
        self.env.setdefault(name, os.environ.get(name))
        os.environ[name] = value


if __name__ == "__main__":
    import inspect
    import os
    import tempfile
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            mp = _Patch()
            params = inspect.signature(fn).parameters
            with tempfile.TemporaryDirectory() as tmp:
                args = {"monkeypatch": mp, "tmp_path": Path(tmp)}
                fn(*[args[p] for p in params])
            for obj, attr, old in reversed(mp.undo):
                setattr(obj, attr, old)
            for k, v in mp.env.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
            print("ok", name)
