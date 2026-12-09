"""Run every Rosetta Code solution in rosetta/solutions/ and check it twice.

    python rosetta/check.py            # check them all
    python rosetta/check.py --wiki out # also write paste-ready wiki text, one file per task, into out/

Each task is three files with the same name:

    <name>.trawl    the solution, run through the real engine
    <name>.md       one short paragraph for the wiki, above the code, after a line <!-- task: Rosetta task title -->
    <name>.py       an independent answer in plain Python (no engine code): print() what the solution must print

A solution counts only when the engine's output and the Python answer match exactly. The wiki text uses the output
the engine really printed, so what goes on Rosetta Code is always what the language does today.
"""

import argparse
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOLUTIONS = HERE / "solutions"
LANG = "Trawl"
EXT = ".trawl"
HIGHLIGHT = "text"  # Rosetta Code's highlighter has no Trawl lexer (and Forth's would misread # comments)


def engine(path, how):
    """The reference interpreter, or (for a search too long for it) the native compiler through C."""
    if how == "fast":
        return [sys.executable, "-m", "trawl", "fast", str(path)]
    return [sys.executable, "-m", "trawl", "run", str(path)]


def run(cmd, timeout=120):
    """What cmd prints. Spaces at the end of a line and blank lines at the very end don't count (Trawl's `.` prints
    a space after every number, and a closing `cr` leaves a blank line); everything else, inner blank lines included,
    must match."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}  # for `trawl`/`node`; the -I answer scripts get -X utf8
    # Own process group, so a timeout also stops the compiled program `trawl fast` starts (it holds the pipes open).
    group = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                            cwd=ROOT, env=env, **group)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:  # something outside the tree still holds the pipes; stop waiting for it
            proc.kill()
        raise RuntimeError(f"no answer after {timeout} s") from None
    if proc.returncode != 0:
        raise RuntimeError(f"exit {proc.returncode}: {err.strip()[:300]}")
    return "\n".join(line.rstrip(" ") for line in out.split("\n")).rstrip("\n")


def wiki(task, prose, code, output):
    return (f"=={{{{header|{LANG}}}}}==\n{prose.strip()}\n"
            f"<syntaxhighlight lang=\"{HIGHLIGHT}\">\n{code.rstrip()}\n</syntaxhighlight>\n"
            f"{{{{out}}}}\n<pre>\n{output}\n</pre>\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wiki", metavar="DIR", help="write paste-ready wiki text for each passing task here")
    ap.add_argument("names", nargs="*", help="only these tasks (file names without the extension)")
    args = ap.parse_args()
    paths = sorted(SOLUTIONS.glob("*" + EXT))
    if args.names:
        paths = [p for p in paths if p.stem in args.names]
    if not paths:
        sys.exit("no solutions found")
    failed = 0
    for path in paths:
        name = path.stem
        try:
            prose = path.with_suffix(".md").read_text(encoding="utf-8")
            notes = dict(re.findall(r"<!-- (\w+): (.*?) -->", prose))
            got = run(engine(path, notes.get("engine", "run")), timeout=600)
            want = run([sys.executable, "-I", "-X", "utf8", str(path.with_suffix(".py"))], timeout=600)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as err:
            print(f"FAIL  {name}: {err}")
            failed += 1
            continue
        if got != want:
            print(f"FAIL  {name}: the engine and the Python answer differ")
            for a, b in zip(got.splitlines() + ["(nothing)"] * 9, want.splitlines() + ["(nothing)"] * 9):
                if a != b:
                    print(f"      engine: {a}\n      python: {b}")
                    break
            failed += 1
            continue
        print(f"ok    {name}")
        if args.wiki:
            out = Path(args.wiki)
            out.mkdir(parents=True, exist_ok=True)
            task = notes["task"]
            body = "\n".join(line for line in prose.splitlines() if not line.startswith("<!-- "))
            code = path.read_text(encoding="utf-8")
            (out / f"{name}.wiki").write_text(f"<!-- paste under: {task} -->\n" + wiki(task, body, code, got),
                                              encoding="utf-8")
    print(f"\n{len(paths) - failed} of {len(paths)} verified")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
