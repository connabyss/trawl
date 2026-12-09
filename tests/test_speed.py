"""Offline checks for benchmarks/speed.py (the speed keeper). The timing itself runs in CI (.github/workflows/speed.yml)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("speed", Path(__file__).resolve().parent.parent / "benchmarks" / "speed.py")
speed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(speed)


def test_ten_percent_slower_is_the_line():
    assert speed.compare(1.10, 1.0) == (True, 1.1)
    assert speed.compare(1.11, 1.0) == (False, 1.11)
    assert speed.compare(0.5, 1.0)[0] is True


def test_every_program_reports_its_answer_the_same_way():
    assert speed.answer("done to 3016777217 cands=72\nk=10 none in (3000000000, 3040000000]\n") == "0"
    assert speed.answer("0\n") == "0"
    assert speed.answer("19295451536\n") == "19295451536"
    assert speed.answer("") == ""


def test_base_checkout_is_made_absolute():
    assert speed.base_of(["--base", ".main"]).is_absolute()
    assert speed.base_of([]) is None


def test_every_program_scans_the_same_numbers():
    c = speed.windows(speed.START, speed.END, 1 << 24)
    assert c == speed.windows(speed.START, speed.END, 1 << 20) == 3 * 2 ** 24


def test_one_wrong_run_fails_the_program():
    printed = {"c": iter(["0", "0", "0"]), "trawl": iter(["99", "0", "0"])}
    saved = speed.timed
    speed.timed = lambda cmd: (1.0, next(printed[cmd[0]]))
    try:
        _, outs = speed.median_runs({"c": ["c"], "trawl": ["trawl"]})
    finally:
        speed.timed = saved
    assert speed.wrong_answers(outs) == {"trawl": ["99", "0", "0"]}


def test_every_program_takes_a_turn_after_each_other():
    order = []
    saved = speed.timed
    speed.timed = lambda cmd: order.append(cmd[0]) or (1.0, "0")
    try:
        speed.median_runs({"a": ["a"], "b": ["b"], "c": ["c"]})
    finally:
        speed.timed = saved
    assert order == ["a", "b", "c", "b", "c", "a", "c", "a", "b"]
