"""Flaky-test hunter: the nightly workflow runs the whole suite 3 times on the same code, the way CI does, and this
script reads the JUnit XML of each run. A test that passed in one run and failed in another is flaky. Each one
gets ONE starter issue, titled with the test's name, with a passing and a failing log. If its issue is already
open, the new logs go there as a comment instead of a second issue. No AI involved: fixed text, this repo's own
token. Runs from .github/workflows/flaky-hunter.yml; set the repository variable FLAKY_HUNTER_OFF to true to stop it.

Local dry run (no writes, prints what it would file):
    python -m pytest -q -n auto -o junit_logging=all --junitxml=runs/1.xml   (and again for 2.xml, 3.xml)
    GITHUB_REPOSITORY=connabyss/trawl python .github/flaky_hunter.py runs/*.xml --dry-run
"""
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import file_issue  # noqa: E402  every robot opens its issues through the same door

LABEL = "flaky"
STARTER = "good first issue"
BOT = "github-actions[bot]"  # who posts as the workflow's GITHUB_TOKEN; only its issues count as ours
MAX_NEW = 3  # new issues per night at most, so one bad night can't bury the tracker
LOG_CHARS = 3500
FOOTER = ("\n\n<sub>This note is automatic and has no AI in it: the flaky-test hunter runs the tests 3 times "
          "every night and files tests that both pass and fail.</sub>")


# ---------- reading the runs ----------

HEADER = re.compile(r"^-{3,} (Captured \w+(?: \w+)?) -{3,}$", re.M)


def tidy(text):
    """junit_logging=all writes a header for every capture, empty or not: keep only the ones with something in them."""
    parts = HEADER.split(text)
    out = [parts[0].strip()] if parts[0].strip() else []
    for name, body in zip(parts[1::2], parts[2::2]):
        if body.strip():
            out.append(f"{name}:\n{body.strip()}")
    return "\n".join(out)


def outcomes(xml_text):
    """{test id: (outcome, log)} for one run. outcome is "passed", "failed" or "skipped"; an error in setup or
    teardown counts as failed. The id is the classname plus the name, e.g. tests.test_cli::test_trace[3]."""
    found = {}
    for case in ET.fromstring(xml_text).iter("testcase"):
        tid = f"{case.get('classname', '')}::{case.get('name', '')}"
        bad = case.find("failure")
        if bad is None:
            bad = case.find("error")
        if bad is not None:
            outcome = "failed"
        elif case.find("skipped") is not None:
            outcome = "skipped"
        else:
            outcome = "passed"
        parts = []
        if bad is not None:
            parts.append("\n".join(x for x in (bad.get("message"), bad.text) if x))
        for tag in ("system-out", "system-err"):
            el = case.find(tag)
            text = tidy(el.text or "") if el is not None else ""
            if text:
                parts.append(f"--- {tag} ---\n{text}")
        # xdist can report a test twice when a failed setup is followed by its teardown: a failure wins
        if found.get(tid, ("",))[0] != "failed":
            found[tid] = (outcome, "\n\n".join(parts).strip())
    return found


def flaky(runs):
    """Tests that passed in at least one run and failed in at least one other, in name order:
    [(test id, passes, fails, a passing log, a failing log)]. Skipped runs don't count either way."""
    seen = {}
    for run in runs:
        for tid, (outcome, log) in run.items():
            if outcome != "skipped":
                seen.setdefault(tid, []).append((outcome, log))
    out = []
    for tid in sorted(seen):
        passed = [log for o, log in seen[tid] if o == "passed"]
        failed = [log for o, log in seen[tid] if o == "failed"]
        if passed and failed:
            out.append((tid, len(passed), len(failed), passed[0], failed[0]))
    return out


# ---------- the issue text ----------

def fence(text):
    """A code fence longer than any run of backticks in the log, so a log can't close its own block."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def log_block(summary, log):
    log = log or "(no output was captured for this run)"
    if len(log) > LOG_CHARS:
        log = "...\n" + log[-LOG_CHARS:]
    f = fence(log)
    return f"<details><summary>{summary}</summary>\n\n{f}\n{log}\n{f}\n</details>"


def marker(tid):
    return f"<!-- flaky-hunter:{tid} -->"


def title(tid):
    return f"Flaky test: {tid}"[:200]


def logs(passes, fails, pass_log, fail_log, run_url):
    runs = passes + fails
    where = f"In [last night's run]({run_url})" if run_url else "Last night"
    return (f"{where} it passed {passes} time{'s' * (passes != 1)} and failed {fails} time{'s' * (fails != 1)} "
            f"out of {runs}, on the same code.\n\n"
            + log_block("The failing run", fail_log) + "\n\n" + log_block("A passing run", pass_log))


def issue_body(tid, passes, fails, pass_log, fail_log, run_url):
    return (f"{marker(tid)}\nThe test `{tid}` is flaky: it sometimes passes and sometimes fails without any change "
            "to the code. A test like that teaches everyone to ignore red checks, so it's worth fixing.\n\n"
            + logs(passes, fails, pass_log, fail_log, run_url) + "\n\n"
            "**A good first fix.** How to start:\n"
            "1. Compare the two logs. The failing one usually names the line and the value that was off.\n"
            "2. CI runs the tests in parallel (`python -m pytest -q --all -n auto`), so the order changes from "
            "run to run. Look for something the test shares with other tests: a file, a folder, the current "
            "directory, an environment variable, a global, or a clock.\n"
            "3. Run the suite with `-n auto` a few times in a row on your own computer until you see it fail. "
            "Once you know what it shares, you can usually make it fail on purpose.\n"
            "4. Open a pull request that makes it pass every time. Don't just retry it.\n\n"
            "Comment here first to say you're taking it." + FOOTER)


# ---------- GitHub (gh api, like the repo's other helpers) ----------

def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    if data is not None:
        cmd += ["--input", "-"]
    out = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out) if out.strip() else None


def pages(path):
    page = 1
    while True:
        sep = "&" if "?" in path else "?"
        batch = gh(f"{path}{sep}per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def ours(repo):
    """{test id: issue number} for the open issues this robot filed. Only issues the workflow itself opened count,
    so nobody can steer the logs into their own issue by pasting the marker."""
    found = {}
    for issue in pages(f"repos/{repo}/issues?state=open"):
        if "pull_request" in issue or (issue.get("user") or {}).get("login") != BOT:
            continue
        m = re.search(r"<!-- flaky-hunter:(.+?) -->", issue.get("body") or "")
        if m:
            found.setdefault(m.group(1), issue["number"])
    return found


def report(repo, found, run_url, dry):
    """Files or updates one issue per flaky test. Returns [(test id, "new" | "update" | "skip" | "held", issue number)]."""
    if not found:
        return []
    open_now = {} if dry else ours(repo)
    if not dry:
        for name, color, desc in ((LABEL, "d93f0b", "A test that both passes and fails on the same code"),
                                  (STARTER, "7057ff", "Good for newcomers")):
            try:
                gh(f"repos/{repo}/labels", "-X", "POST", "-f", f"name={name}", "-f", f"color={color}",
                   "-f", f"description={desc}")
            except subprocess.CalledProcessError:
                pass  # it exists
    done, new = [], 0
    for tid, passes, fails, pass_log, fail_log in found:
        n = open_now.get(tid)
        if n:
            if not dry:
                gh(f"repos/{repo}/issues/{n}/comments", data={"body":
                   "Still flaky. " + logs(passes, fails, pass_log, fail_log, run_url) + FOOTER})
            done.append((tid, "update", n))
        elif new >= MAX_NEW:
            done.append((tid, "skip", None))
        else:
            new += 1
            if dry:
                print(f"--- would file: {title(tid)}\n{issue_body(tid, passes, fails, pass_log, fail_log, run_url)}")
                done.append((tid, "new", None))
            else:
                issue = file_issue.open_issue(
                    repo, title(tid), issue_body(tid, passes, fails, pass_log, fail_log, run_url), [LABEL, STARTER],
                    "contributor", *file_issue.via(gh))
                done.append((tid, "new", issue["number"]) if issue else (tid, "held", None))
    return done


def main(argv):
    dry = "--dry-run" in argv
    if os.environ.get("FLAKY_HUNTER_OFF", "").lower() == "true":
        print("FLAKY_HUNTER_OFF is true: doing nothing.")
        return 0
    files = [Path(a) for a in argv if not a.startswith("--")]
    runs = [outcomes(f.read_text(encoding="utf-8")) for f in files if f.is_file() and f.stat().st_size]
    # A run with no XML died before pytest could write it (runner trouble, a timeout): it proves nothing.
    if len(runs) < 2:
        print(f"only {len(runs)} run(s) wrote results: need 2 to compare, so nothing to report")
        return 0
    found = flaky(runs)
    print(f"{len(runs)} runs, {len(found)} flaky test(s)")
    repo = os.environ.get("GITHUB_REPOSITORY", "connabyss/trawl")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    run_id = os.environ.get("GITHUB_RUN_ID")
    run_url = f"{server}/{repo}/actions/runs/{run_id}" if run_id else ""
    for tid, what, n in report(repo, found, run_url, dry):
        print(f"{what}: {tid}{f' (#{n})' if n else ''}{' (dry run)' if dry else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
