"""Offline checks for .github/fresh_catch.py (the nightly Fresh Catch): a made-up OEIS, no network.
Runs under pytest or on its own (python3 tests/test_fresh_catch.py)."""
import importlib.util
import json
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
            assert fc.main(["catch", "--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"]) == 0
            log = (d / "out" / "catches.jsonl").read_text(encoding="utf-8").splitlines()
            assert len(log) == fc.KEEP
            first = json.loads(log[0])
            key = (d / "out" / "catches" / f"{first['id']}.trawl").read_text(encoding="utf-8")
            assert fc.terms_of(key) == first["terms"]  # the header is comments, the file still runs
            page = (d / "out" / "README.md").read_text(encoding="utf-8")
            assert "## 2026-12-10" in page and f"catches/{first['id']}.trawl" in page
            assert "https://oeis.org/search?q=" in page and "never submitted to the OEIS" in page
            # same night again: nothing changes
            assert fc.main(["catch", "--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"]) == 0
            assert len((d / "out" / "catches.jsonl").read_text(encoding="utf-8").splitlines()) == fc.KEEP
            # next night: new catches, none repeating an old one
            assert fc.main(["catch", "--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-11"]) == 0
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
            fc.main(["catch", "--oeis", str(d / "s.txt"), "--out", str(d / "out"), "--date", "2026-12-10"])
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
    # the pull request preview can't write, and starts from an empty folder so the changed code really runs
    preview = wf[wf.index("\n  preview:"):wf.index("\n  # Runs a stranger")]
    assert "contents: read" in preview and "write" not in preview and "fetch" not in preview
    # the job that runs a stranger's program gets no token and no write access
    judge = wf[wf.index("\n  judge:"):wf.index("\n  post:")]
    assert "permissions: {}" in judge and "GH_TOKEN" not in judge and "persist-credentials: false" in judge
    # and the job with write access never runs one
    post = wf[wf.index("\n  post:"):]
    assert " judge " not in post.replace("--verdict", "")


# ---------- the game ----------

def a_catch():
    c = fc.night(tiny(), "2026-12-10")[0]
    c.update(id="2026-12-10-1", date="2026-12-10")
    return c


def test_a_submission_is_the_trawl_block_in_a_comment():
    assert fc.submission("hi\n```trawl\n1 . 2 .\n```\nbye") == "1 . 2 .\n"
    assert fc.submission("```\n3 .\n```") == "3 .\n"
    assert fc.submission("```python\nprint(1)\n```\n```trawl\n4 .\n```") == "4 .\n"
    assert fc.submission("```python\nprint(1)\n```") is None
    assert fc.submission("no code here") is None


def test_the_judge_checks_30_terms_and_counts_tokens():
    c = a_catch()
    assert len(c["check"]) == fc.CHECK and c["check"][:fc.TERMS] == c["terms"]
    robot = fc.score(c["code"])
    thirty = c["code"].replace(f" {fc.TERMS} ", f" {fc.CHECK} ", 1)
    v = fc.judge(thirty, c, robot)
    assert v["ok"] and not v["record"] and v["tokens"] == robot  # same length isn't a record
    assert fc.judge(thirty, c, robot + 1)["record"]
    assert fc.score("# a long comment\n1 .") == 2  # comments don't count
    short = fc.judge(c["code"], c, robot)  # the shown 20 aren't enough
    assert not short["ok"] and "only 20 numbers" in short["reason"]
    table = " ".join(f"{t} ." for t in c["check"][:29]) + " 1 ."
    assert "term 30 should be" in fc.judge(table, c, 999)["reason"]  # a guess at the hidden terms fails
    assert "error" in fc.judge("1 0 / .", c, 999)["reason"]
    assert "only `use stdlib`" in fc.judge("use ../../secret 1 .", c, 999)["reason"]
    # a byte-order mark in front can't sneak a `use` past the check (the parser drops it before reading)
    assert "only `use stdlib`" in fc.judge("\ufeffuse ../tests/programs/hello", c, 999)["reason"]
    assert "only `use stdlib`" in fc.judge("1 . \ufeffuse ../tests/programs/hello", c, 999)["reason"]


def test_the_reply_never_pings_or_links_from_player_text():
    c = a_catch()
    v = {"ok": False, "record": False, "tokens": 3,
         "reason": "no word `@octocat` <b>hi</b> see #1 [click](https://example.com)\n# big"}
    text = fc.reply(v, "player1", c, 10, None)
    shown = text.split("\n")[0]
    assert "@octocat" not in text and "#1" not in text and "\n# big" not in text
    # the player's words sit in one code span, where links and markup show as plain text
    assert shown.count("`") == 2 and "[click](https://example.com)" in shown.split("`")[1]
    # and nothing is HTML-escaped there, or the player would read "&lt;b&gt;" instead of their own word
    assert "<b>hi</b>" in shown.split("`")[1]
    win = fc.reply({"ok": True, "record": True, "tokens": 9, "reason": ""}, "player1", c, 10, None)
    assert "Trophy Wall" in win and "new record" in win


def test_judge_then_record_puts_a_winner_on_the_wall():
    c = a_catch()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "catches.jsonl").write_text(json.dumps(c) + "\n", encoding="utf-8")
        golf = c["code"].replace(f" {fc.TERMS} ", f" {fc.CHECK} ", 1)
        robot = fc.score(c["code"])
        # pretend the record to beat is longer than the robot's key, so the robot's own 30-term version wins it
        (d / "wall.json").write_text(json.dumps({c["id"]: {"tokens": robot + 1, "robot": robot + 1, "login": "x",
                                                            "url": fc.REPO + "/issues/1"}}), encoding="utf-8")
        event = {"issue": {"state": "open", "body": f"<!-- fresh-catch: {c['id']} -->"},
                 "comment": {"body": f"mine:\n```trawl\n{golf}```", "user": {"login": "fish-er", "type": "User"},
                             "html_url": fc.REPO + "/issues/9#issuecomment-1"}}
        (d / "e.json").write_text(json.dumps(event), encoding="utf-8")
        fc.main(["judge", "--event", str(d / "e.json"), "--out", str(d), "--verdict", str(d / "v.json")])
        v = json.loads((d / "v.json").read_text(encoding="utf-8"))
        assert v["ok"] and v["record"] and v["login"] == "fish-er"
        fc.main(["record", "--out", str(d), "--verdict", str(d / "v.json")])
        wall = json.loads((d / "wall.json").read_text(encoding="utf-8"))
        assert wall[c["id"]]["login"] == "fish-er" and wall[c["id"]]["tokens"] == robot
        assert "fish-er" in (d / "README.md").read_text(encoding="utf-8")
        # the same verdict again isn't a new record, and its reply stops saying so
        fc.main(["record", "--out", str(d), "--verdict", str(d / "v.json")])
        assert json.loads((d / "wall.json").read_text(encoding="utf-8")) == wall
        again = json.loads((d / "v.json").read_text(encoding="utf-8"))
        assert not again["record"] and "new record" not in again["text"] and "got there first" in again["text"]
        # bots and closed issues are never judged
        for change in ({"comment": dict(event["comment"], user={"login": "b", "type": "Bot"})},
                       {"issue": dict(event["issue"], state="closed")}):
            (d / "e.json").write_text(json.dumps(dict(event, **change)), encoding="utf-8")
            fc.main(["judge", "--event", str(d / "e.json"), "--out", str(d), "--verdict", str(d / "v.json")])
            assert json.loads((d / "v.json").read_text(encoding="utf-8")) == {"skip": True}


def test_challenges_roll_three_at_a_time_and_never_twice():
    c = a_catch()
    calls, issues = [], [
        {"number": n, "state": "open", "body": f"<!-- fresh-catch: 2026-12-0{n}-1 -->"} for n in (1, 2, 3)]

    def api(path, *args, data=None):
        calls.append((path, args, data))
        if path.endswith(f"issues?labels={fc.LABEL}&state=all&per_page=100"):
            return issues
        if data is not None:
            return {"number": 4}
        return None

    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "catches.jsonl").write_text(json.dumps(c) + "\n", encoding="utf-8")
        assert fc.open_challenge("o/r", Path(d), api) == 4
        closed = [p for p, a, _ in calls if "state=closed" in a]
        assert closed == ["repos/o/r/issues/1"]  # only the oldest closes: 2 old + 1 new = 3 open
        made = [x for x in calls if x[2] is not None][0][2]
        assert made["labels"] == [fc.LABEL] and f"<!-- fresh-catch: {c['id']} -->" in made["body"]
        issues.append({"number": 4, "state": "open", "body": made["body"]})
        calls.clear()
        assert fc.open_challenge("o/r", Path(d), api) is None  # this catch already has its issue
        assert not [x for x in calls if x[2] is not None]


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
