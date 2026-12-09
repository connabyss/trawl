"""Speed keeper: times one real research job three ways on the same machine, three runs each, and keeps the median.

The job is the A343507 search (Erdős #727) over one slice with no answer in it, so every program scans all of it:
  - hand-written C (benchmarks/vs/a343507.c, gcc -O2),
  - Trawl, native (trawl build examples/a343507.trawl),
  - the same algorithm in plain Python (benchmarks/a343507.py).
Every program must print the same answer (0), or the run fails: a fast wrong answer is not a speedup.

  python benchmarks/speed.py                        time this checkout, print JSON
  python benchmarks/speed.py --base OTHER_CHECKOUT  also time OTHER_CHECKOUT's Trawl, taken in turns with this one,
                                                    and fail if this one is more than 10% slower (CI, on a PR)
The chart: connabyss.github.io/speed/ (data on this repo's `speed` branch, one point per merge to main).
"""
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# All three scan whole windows from START + 1 while lo <= END + 64: C 2^24 numbers a window, Trawl and Python 2^20.
# END - START = 3 * 2^24 - 64 makes that exactly 3 * 2^24 numbers for every program, so they do the same work.
M, START = 10, 3000000000
END = START + 3 * 2 ** 24 - 64   # about 50 million numbers: about a second in C on a GitHub runner
RUNS = 3
ALARM = 1.10  # more than 10% slower than main fails the pull request


def timed(cmd, cwd=None):
    t = time.perf_counter()
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
    return time.perf_counter() - t, out


def build_trawl(checkout, work):
    """A native build of the slice with that checkout's own compiler. Returns the program's path."""
    folder = Path(work) / ("t" + str(abs(hash(str(checkout)))))
    shutil.copytree(Path(checkout) / "examples", folder)
    (folder / "slice.trawl").write_text(f"use a343507\n{M} {START} {END} search .\n", encoding="utf-8")
    env = dict(os.environ, PYTHONPATH=str(checkout))
    r = subprocess.run([sys.executable, "-m", "trawl", "build", "slice.trawl"], cwd=folder, env=env,
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"~ trawl build failed for {checkout}:\n{r.stdout}{r.stderr}")
    exe = folder / ("slice.exe" if os.name == "nt" else "slice")
    return [str(exe)]


def build_c(work):
    exe = Path(work) / "e727"
    subprocess.run([os.environ.get("CC", "gcc"), "-O2", "-o", str(exe), str(ROOT / "benchmarks/vs/a343507.c"), "-lm"],
                   check=True, capture_output=True, text=True)
    return [str(exe), str(M), str(M), str(START), str(END)]


def answer(out):
    """The last answer a program printed. The C tool says "none in (a, b]" where the others print 0."""
    last = out.strip().splitlines()[-1] if out.strip() else ""
    return "0" if "none in" in last else (last.split()[-1] if last else "")


def median_runs(programs):
    """Runs every program RUNS times, taking turns (A B C, then B C A, ...), so a noisy moment hits them all alike."""
    times = {k: [] for k in programs}
    outs = {k: [] for k in programs}
    names = list(programs)
    for r in range(RUNS):
        for k in names[r % len(names):] + names[:r % len(names)]:  # a new order each round: nobody always goes after C
            cmd = programs[k]
            s, out = timed(cmd)
            times[k].append(s)
            outs[k].append(answer(out))
    return {k: round(statistics.median(v), 3) for k, v in times.items()}, outs


def wrong_answers(outs):
    """Every timed run's answer must be 0, not just the last one: one wrong run fails the whole program."""
    return {k: v for k, v in outs.items() if any(a != "0" for a in v)}


def windows(start, end, width):
    """How many numbers a program scans: whole windows from start + 1 while lo <= end + 64."""
    count, lo = 0, start + 1
    while lo <= end + 64:
        count, lo = count + 1, lo + width
    return count * width


def compare(seconds, base_seconds, alarm=ALARM):
    """(ok, ratio) for this Trawl against main's on the same machine. Pure, for the tests."""
    ratio = seconds / base_seconds if base_seconds else 1.0
    return ratio <= alarm, round(ratio, 3)


def base_of(argv):
    """The --base checkout as an absolute path: trawl build runs from a temp folder, where a relative one is lost."""
    return Path(argv[argv.index("--base") + 1]).resolve() if "--base" in argv else None


def main(argv):
    base = base_of(argv)
    with tempfile.TemporaryDirectory() as work:
        programs = {"c": build_c(work), "trawl": build_trawl(ROOT, work),
                    "python": [sys.executable, str(ROOT / "benchmarks/a343507.py"), str(M), str(START), str(END)]}
        if base:
            programs["trawl_main"] = build_trawl(base, work)
        med, outs = median_runs(programs)
    wrong = wrong_answers(outs)
    result = {"job": f"A343507 search, m = {M}, n in ({START}, {END}]", "runs": RUNS, "seconds": med,
              "trawl_vs_c": round(med["trawl"] / med["c"], 2), "python_vs_trawl": round(med["python"] / med["trawl"], 2),
              "machine": f"{platform.system()} {platform.machine()}, {os.cpu_count()} cores"
                         + (" (GitHub runner)" if os.environ.get("GITHUB_ACTIONS") else ""),
              "sha": os.environ.get("GITHUB_SHA", ""), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if os.environ.get("GITHUB_RUN_ID"):
        result["run"] = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY')}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    print(json.dumps(result, indent=1))
    if wrong:
        print(f"~ wrong answer from {', '.join(wrong)}: {wrong} (every program must print 0 for this slice)")
        return 1
    if base:
        ok, ratio = compare(med["trawl"], med["trawl_main"])
        print(f"Trawl on this pull request: {med['trawl']} s; on main: {med['trawl_main']} s (x{ratio}).")
        if not ok:
            print(f"~ Trawl got {round((ratio - 1) * 100)}% slower than main on the same machine (the alarm is at "
                  f"{round((ALARM - 1) * 100)}%). If it's noise, re-run the job; if it's real, say why in the pull request.")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
