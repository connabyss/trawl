"""Offline check for the merge thank-you's "Want another?" offer: a fake `gh`, no network. Runs under pytest or on
its own (python3 tests/<this file>). 12-11 (bite PR 417): the offer named an issue as "nobody has picked it up yet"
while an open pull request ("Fixes #415") was already fixing it. A claim can be a pull request, not only a comment
or an assignee, and when open pull requests can't be read, no starter is offered."""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

FLOW = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "welcome.yml").read_text(encoding="utf-8")
THANKS = FLOW.split("          thank_you() {\n", 1)[1].split("\n          }\n", 1)[0]
FN = "thank_you() {\n" + textwrap.dedent(THANKS) + "\n}\n"

FAKE_GH = r'''#!/usr/bin/env bash
args="$*"
case "$args" in
  *"/files"*) echo "src/x.py" ;;
  *"pulls/7 --jq"*) printf '' ;;
  *"labels=good%20first%20issue"*) printf '%s' "$FAKE_OPEN" ;;
  *"pulls?state=open"*) [ "$FAKE_PRS" = FAIL ] && exit 1
    # one line per page: without --paginate only the first page comes back
    if [[ $* == *--paginate* ]]; then printf '%s' "$FAKE_PRS"; else printf '%s' "$FAKE_PRS" | head -n 1; fi ;;
  *"is:merged merged:<"*) echo 2 ;;
  *"is:pull-request is:merged"*) echo "" ;;
  *"is:issue"*) echo 0 ;;
esac
'''

ISSUES = "415\tAdd the README in Indonesian\thttps://x/415\n31\tTidy the README badges\thttps://x/31\n"


def thank(prs):
    with tempfile.TemporaryDirectory() as tmp:
        gh = Path(tmp) / "gh"
        gh.write_text(FAKE_GH, encoding="utf-8")
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        env = dict(os.environ, PATH=f"{tmp}{os.pathsep}{os.environ['PATH']}", REPO="connabyss/x", NAME="X",
                   OWNER_LOGIN="connabyss", EASY="E", RELEASE_NOTE="", PLAYGROUND="", PLAY_URL="", TREE="T",
                   FAKE_OPEN=ISSUES, FAKE_PRS=prs)
        script = FN + 'thanks_mark="<!-- welcome:merged -->"\nthank_you 7 amy 2026-12-02T01:00:00Z "fix: a thing" ""\n'
        return subprocess.run(["bash", "-c", script], env=env, check=True, capture_output=True, text=True).stdout


def test_a_starter_an_open_pull_request_already_fixes_is_not_offered():
    if sys.platform == "win32" or not shutil.which("bash"):
        import pytest
        pytest.skip("the workflow step is bash")  # reported as skipped, never as a pass
    out = thank("docs: Indonesian README Fixes #415\n")
    assert "x/415" not in out and "[Tidy the README badges](https://x/31) is open" in out, out
    out = thank("something Fixes #4150\n")  # #4150 is not #415: only the whole number counts
    assert "x/415)" in out, out
    out = thank("docs: typo #9\ndocs: Indonesian README Fixes #415\n")  # a claim on a later page still counts
    assert "x/415" not in out and "[Tidy the README badges](https://x/31) is open" in out, out
    out = thank("Fixes #415 and #31\n")  # every starter taken: the plain list
    assert "x/415" not in out and "x/31" not in out and "[good first issues](E)" in out, out
    out = thank("FAIL")  # pull requests unreadable: offer none rather than one that may be taken
    assert "x/415" not in out and "x/31" not in out and "[good first issues](E)" in out, out


if __name__ == "__main__":
    test_a_starter_an_open_pull_request_already_fixes_is_not_offered()
    print("ok: welcome offer check")
