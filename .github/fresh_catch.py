"""Fresh Catch: every night, Trawl makes up integer sequences and keeps the ones the OEIS has never seen.

How a night goes (plain Python and Trawl's own interpreter, no AI):
  1. Download that day's copy of the whole OEIS (oeis.org/stripped.gz, the file the OEIS itself offers for
     download and updates daily). One download a night, nothing else: the OEIS asks robots not to use /search.
  2. Write small Trawl programs from a few shapes (a "river": x -> x + f(x); a "net": the numbers n where
     something holds), with the parts picked by a random number generator seeded with the date.
  3. Run each one with Trawl's reference interpreter and take its first 20 terms.
  4. Throw it back if it's dull (repeats, a straight line) or if ANY 8 terms in a row appear anywhere in the
     OEIS, in any entry, at any position.
  5. Keep the best 3 of the night: the near misses, whose first terms run longest in a row inside some OEIS entry
     (counted in digits, so matching big terms counts for more), at most 2 of one shape.

Each catch is dated in git (the `fresh-catch` branch) and ships with its Trawl program as the answer key, so it
can't be in the training data of any AI trained before that date. These are never submitted to the OEIS.

The game: the night's best catch gets a challenge issue (at most 3 open; the oldest closes itself). Anyone who
comments a Trawl program that prints its first 30 terms in fewer tokens than the record goes on the Trophy Wall.

  python .github/fresh_catch.py catch --oeis stripped.gz --out DIR [--date YYYY-MM-DD]
  python .github/fresh_catch.py challenge --out DIR --repo OWNER/NAME     (opens/closes issues with gh api)
  python .github/fresh_catch.py judge --event EVENT.json --out DIR --verdict V.json   (runs the player's program)
  python .github/fresh_catch.py record --out DIR --verdict V.json                     (updates the wall)
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from trawl.interp import TrawlError, run_source  # noqa: E402
from trawl.lang import tokens  # noqa: E402

TERMS = 20          # terms each catch prints
CHECK = 30          # terms a player's program must print (only the first 20 are shown)
OPEN = 3            # challenge issues open at once, at most
LABEL = "fresh-catch"
WINDOW = 8          # any this many terms in a row found in the OEIS = not fresh
KEEP = 3            # catches per night
TRIES = 4000        # programs tried per night, at most
POOL = 60           # fresh candidates looked at before picking the best KEEP
MAX_STEPS = 2_000_000
MAX_TERM = 10**15   # keep the numbers human-sized
MIN_ENTRIES = 300_000  # the OEIS has over 390,000; fewer means the download was cut short
REPO = "https://github.com/connabyss/trawl"
BRANCH = "fresh-catch"

# Parts take x from the stack and leave one number. Each has the Trawl code and the words a person reads.
PARTS = [
    ("{b} digsum", "the digit sum of x in base {b}"),
    ("{b} digsum dup *", "the square of the digit sum of x in base {b}"),
    ("{b} digsum {k} *", "{k} times the digit sum of x in base {b}"),
    ("spf", "the smallest prime factor of x"),
    ("{k} %", "x mod {k}"),
    ("{k} /", "x divided by {k}, rounded down"),
    ("{b} digsum {k} %", "the digit sum of x in base {b}, mod {k}"),
    ("dup {b} digsum %", "x mod its digit sum in base {b}"),
]

# Tests take n and leave 1 (keep it) or 0.
TESTS = [
    ("{b} digsum prime", "the digit sum of n in base {b} is prime"),
    ("dup {b} digsum swap {c} digsum =", "n has the same digit sum in base {b} as in base {c}"),
    ("dup {b} digsum % 0 =", "n is a multiple of its digit sum in base {b}"),
    ("dup {b} digsum dup * + prime", "n plus the square of its digit sum in base {b} is prime"),
    ("dup spf + 1 + prime", "n plus its smallest prime factor plus 1 is prime"),
    ("dup {b} digsum swap {c} digsum %  0 =", "n's digit sum in base {b} is a multiple of its digit sum in base {c}"),
    ("{b} altsum {k} %  0 =", "the alternating digit sum of n in base {b} is a multiple of {k}"),
    ("dup {b} digsum + prime", "n plus its digit sum in base {b} is prime"),
    ("dup {b} digsum swap {c} digsum + prime", "n's digit sums in base {b} and base {c} add up to a prime"),
]


def _fill(rng, code, words):
    b, c = rng.sample(range(2, 13), 2)
    k = rng.randint(2, 9)
    return code.format(b=b, c=c, k=k), words.format(b=b, c=c, k=k)


def river(rng):
    """x -> x + p(x), or x + p(x) + q(x), or x + p(x) * q(x), from a small start."""
    start = rng.randint(2, 9)
    p_code, p_words = _fill(rng, *rng.choice(PARTS))
    shape = rng.choice(["one", "plus", "times"])
    if shape == "one":
        step, rule = f"dup {p_code} +", f"x + {p_words}"
    else:
        q_code, q_words = _fill(rng, *rng.choice(PARTS))
        if q_code == p_code:
            return None
        op, joiner = ("+", "plus") if shape == "plus" else ("*", "times")
        step, rule = f"dup {p_code} over {q_code} {op} +", f"x + ({p_words}) {joiner} ({q_words})"
    words = f"start at {start}, then x becomes {rule}"
    template = f": step {step} ;\n{start} {{n}} [ swap dup . step swap 1 - ] drop drop\n"
    return {"family": "river", "rule": words, "template": template}


def net(rng):
    """The numbers n >= 1 (2 when it uses spf) where a test holds (sometimes two tests at once)."""
    t_code, t_words = _fill(rng, *rng.choice(TESTS))
    if rng.random() < 0.4:
        u_code, u_words = _fill(rng, *rng.choice(TESTS))
        if u_code == t_code:
            return None
        t_code, t_words = f"dup {t_code} swap {u_code} *", f"{t_words}, and {u_words}"
    first = 2 if "spf" in t_code else 1  # spf needs n >= 2
    words = f"the numbers n >= {first} where {t_words}"
    template = (f": ok {t_code} ;\n0 1 bury\n"
                f"{first} 1 [ drop dup ok if dup . 1 dig 1 + 1 bury then 1 + 1 dig {{n}} < ] drop drop\n")
    return {"family": "net", "rule": words, "template": template}


def printed(code, max_steps=MAX_STEPS):
    """(the numbers a program prints, None) or (None, why it failed)."""
    try:
        out, _ = run_source(code, max_steps=max_steps)
    except (TrawlError, RecursionError) as e:
        return None, str(e)
    try:
        return [int(t) for t in out.split()], None
    except ValueError:
        return None, "it printed something that isn't a number"


def terms_of(code, n=TERMS):
    """The first n numbers the program prints, or None if it fails, runs too long, prints junk or too few."""
    nums, _ = printed(code)
    return nums if nums is not None and len(nums) == n else None


def dull(terms):
    """True for sequences nobody would care about: repeats, too big, counting, or settling into a pattern."""
    if len(set(terms)) < len(terms) or max(abs(t) for t in terms) > MAX_TERM or min(terms) < 0:
        return True
    gaps = [b - a for a, b in zip(terms, terms[1:])]
    if gaps[:3] == [1, 1, 1]:  # starts by just counting (1, 2, 3, 4 ...): looks like everything at first
        return True
    tail = gaps[len(gaps) // 2:]  # settles into a straight line or a short repeating stride
    return any(all(tail[i] == tail[i + p] for i in range(len(tail) - p)) for p in (1, 2, 3))


class Oeis:
    """The OEIS's stripped file, searched the way the OEIS search box matches terms: anywhere in an entry.

    A plain text search of the whole file takes about 60 ms, too slow for thousands of tries, so a bitmap of
    every 3 terms in a row in the OEIS screens first: a run whose 3-term pieces aren't all in the bitmap can't be
    in the OEIS. Only runs that pass the screen get the real text search, which has the final say.
    """

    BITS = 1 << 28  # 32 MB; about 17 million 3-term pieces leave it mostly empty, so the screen rarely misfires

    def __init__(self, text):
        lines = [ln.strip() for ln in text.splitlines() if ln.startswith("A")]
        self.count = len(lines)
        # one line per entry, "A000045 ,0,1,1,2,3,5," -> "\nA000045 ,0,1,1,2,3,5,"
        self.blob = "\n" + "\n".join(lines) + "\n"
        self.bits = bytearray(self.BITS // 8)
        mask = self.BITS - 1
        for ln in lines:
            t = ln.split(",")[1:-1]
            for i in range(len(t) - 2):
                h = hash((t[i], t[i + 1], t[i + 2])) & mask
                self.bits[h >> 3] |= 1 << (h & 7)

    def _maybe(self, run):
        mask = self.BITS - 1
        t = [str(x) for x in run]
        for i in range(len(t) - 2):
            h = hash((t[i], t[i + 1], t[i + 2])) & mask
            if not self.bits[h >> 3] & (1 << (h & 7)):
                return False
        return True

    @classmethod
    def load(cls, path):
        raw = Path(path).read_bytes()
        text = gzip.decompress(raw).decode("utf-8", "replace") if raw[:2] == b"\x1f\x8b" else raw.decode("utf-8")
        o = cls(text)
        o.sha256 = hashlib.sha256(raw).hexdigest()
        return o

    def find(self, run):
        """A-number of the first entry holding these terms in a row (3 or more), or None."""
        if not self._maybe(run):
            return None
        i = self.blob.find("," + ",".join(map(str, run)) + ",")
        if i < 0:
            return None
        start = self.blob.rfind("\n", 0, i) + 1
        return self.blob[start:start + 7]

    def fresh(self, terms):
        return all(self.find(terms[i:i + WINDOW]) is None for i in range(len(terms) - WINDOW + 1))

    def closest(self, terms):
        """(k, A-number): the most first terms of the sequence that appear in a row somewhere in one OEIS entry."""
        for k in range(min(WINDOW - 1, len(terms)), 2, -1):
            a = self.find(terms[:k])
            if a:
                return k, a
        return 0, None


def night(oeis, date, seen=()):
    """The night's best KEEP fresh catches, as dicts. Same date and same OEIS file = same catches."""
    rng = random.Random(f"fresh-catch {date}")
    seen = {tuple(s) for s in seen}
    pool, tried = [], set()
    for _ in range(TRIES):
        cand = (river if rng.random() < 0.5 else net)(rng)
        if cand is None or cand["template"] in tried:
            continue
        tried.add(cand["template"])
        cand["code"] = cand["template"].format(n=TERMS)
        terms = terms_of(cand["code"])
        if terms is None or dull(terms) or tuple(terms) in seen or not oeis.fresh(terms):
            continue
        seen.add(tuple(terms))
        cand["terms"] = terms
        cand["check"] = terms_of(cand.pop("template").format(n=CHECK), CHECK)  # the 30 terms the game checks
        if cand["check"] is None or cand["check"][:TERMS] != terms:
            continue
        cand["agrees"], cand["relative"] = oeis.closest(terms)
        pool.append(cand)
        if len(pool) >= POOL:
            break
    # best first: the longest near miss, measured in digits the OEIS matched, so a long match of big terms beats
    # a long match of tiny ones. Stable sort: ties keep the order they were found in. At most 2 of one family.
    pool.sort(key=lambda c: -len("".join(map(str, c["terms"][:c["agrees"]]))))
    keep = []
    for c in pool:
        if sum(k["family"] == c["family"] for k in keep) < KEEP - 1:
            keep.append(c)
    return keep[:KEEP]


def program_file(c):
    """The .trawl answer key, with a header a stranger can read."""
    rel = (f"# Closest thing in the OEIS: its first {c['agrees']} terms appear in a row in {c['relative']}, then it splits off.\n"
           if c["relative"] else "# The OEIS doesn't even have its first 3 terms in a row.\n")
    return (f"# Fresh Catch {c['id']}: {c['rule']}.\n"
            f"# Made by Trawl on {c['date']}. No 8 terms in a row of it were anywhere in the OEIS that day\n"
            f"# (checked against all {c['oeis_count']:,} entries of oeis.org/stripped.gz, sha256 {c['oeis_sha256'][:12]}).\n"
            f"{rel}"
            f"# Run it: pip install trawl-lang, then trawl run {c['id']}.trawl\n"
            f"{c['code']}")


def oeis_link(terms):
    return "https://oeis.org/search?q=" + ",".join(map(str, terms[:WINDOW]))


def page(catches, wall=None):
    """README.md for the fresh-catch branch: the Trophy Wall, then every night, newest first."""
    wall = wall or {}
    nights = {}
    for c in catches:
        nights.setdefault(c["date"], []).append(c)
    out = [
        "# Fresh Catch",
        "",
        "Integer sequences that didn't exist yesterday. Every night a GitHub Action has [Trawl](" + REPO + ") make up "
        "small programs, runs them, and keeps the ones the [OEIS](https://oeis.org) has never seen: no 8 terms in a "
        "row of a catch appear anywhere in that day's copy of all of it. No AI writes them; a random number generator "
        "seeded with the date picks the parts, and [the code is short](" + REPO + "/blob/main/.github/fresh_catch.py).",
        "",
        "**Out-fish the robot.** Each night's best catch gets its own [challenge issue](" + REPO + "/issues?q=label%3A"
        + LABEL + "). Comment a Trawl program, in a ```` ```trawl ```` block, that prints its first 30 terms (only 20 are "
        "shown) in fewer tokens than the robot's own answer key. A robot checks it within a few minutes, and the "
        "shortest one lands on the Trophy Wall below. Peeking at the answer key is allowed; the record to beat is "
        "its length.",
        "",
        "**Why AIs should care:** an AI can't have memorized a sequence made after it was trained "
        "([models do fake OEIS tasks with memorized tables](https://arxiv.org/abs/2411.04372)). Give one only the "
        "terms and ask for the rule. Every catch is dated by its git commit. These are never submitted to the OEIS.",
        "",
        "## Trophy Wall",
        "",
    ]
    if wall:
        out += ["| Catch | Record | Robot's answer key | Caught by |", "|---|---|---|---|"]
        for cid in sorted(wall, reverse=True):
            w = wall[cid]
            out.append(f"| [{cid}](catches/{cid}.trawl) | **{w['tokens']} tokens** | {w['robot']} tokens | "
                       f"[{w['login']}](https://github.com/{w['login']}) ([program]({w['url']})) |")
    else:
        out.append("Nobody has out-fished the robot yet. [Be the first](" + REPO + "/issues?q=label%3A" + LABEL
                   + "+is%3Aopen).")
    out.append("")
    for date in sorted(nights, reverse=True):
        out += [f"## {date}", ""]
        for c in nights[date]:
            shown = ", ".join(map(str, c["terms"]))
            rel = (f"its first {c['agrees']} terms appear in a row in [{c['relative']}](https://oeis.org/{c['relative']}), "
                   "then it splits off" if c["relative"] else "the OEIS doesn't even have its first 3 terms in a row")
            out += [
                f"**{c['id']}**: {shown}, ...",
                "",
                f"Closest in the OEIS: {rel} ([search it yourself]({oeis_link(c['terms'])})). "
                f"Answer key ({score(c['code'])} tokens): [{c['id']}.trawl](catches/{c['id']}.trawl)",
                "",
                "<details><summary>The rule (spoiler)</summary>",
                "",
                c["rule"][0].upper() + c["rule"][1:] + ".",
                "",
                "</details>",
                "",
            ]
    return "\n".join(out)


# ---------- the game: challenge issues and the judge ----------

def score(code):
    """A program's length in tokens, the way Trawl reads it: comments don't count."""
    return len(tokens(code))


LIBS = {"stdlib", "numbers", "orbits"}
FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*(\w*)[^\n]*\n(.*?)^[ ]{0,3}\1[ \t]*$", re.M | re.S)


def submission(comment):
    """The Trawl program in a comment: the first ```trawl block, else the first plain ``` block. None if none."""
    blocks = [(m.group(2).lower(), m.group(3)) for m in FENCE.finditer(comment.replace("\r\n", "\n"))]
    for lang, body in blocks:
        if lang in ("trawl", "tide"):
            return body
    for lang, body in blocks:
        if not lang:
            return body
    return None


def judge(code, catch, best):
    """The verdict on one player's program: a dict with ok, record, tokens and a plain reason."""
    code = code.replace("\ufeff", "")  # the parser drops a leading byte-order mark; check what it will really read
    toks = tokens(code)
    for i, t in enumerate(toks):
        if t.text == "use" and (i + 1 >= len(toks) or toks[i + 1].text not in LIBS):
            return {"ok": False, "record": False, "tokens": len(toks),
                    "reason": "only `use stdlib`, `use numbers` and `use orbits` are allowed here"}
    nums, err = printed(code)
    want = catch["check"]
    if nums is None:
        return {"ok": False, "record": False, "tokens": len(toks), "reason": f"it stopped with an error: {err}"}
    for i, w in enumerate(want):
        if i >= len(nums):
            return {"ok": False, "record": False, "tokens": len(toks),
                    "reason": f"it printed only {len(nums)} numbers; it needs the first {CHECK}"}
        if nums[i] != w:
            return {"ok": False, "record": False, "tokens": len(toks),
                    "reason": f"term {i + 1} should be {w}, but it printed {nums[i]}"}
    return {"ok": True, "record": len(toks) < best, "tokens": len(toks), "reason": ""}


def safe(text, limit=300):
    """Text from a player's program, made safe to show inside a `code span` (reply() adds the backticks): no
    backticks to break out of it, no mentions, no newlines. A code span shows links and markup as plain text."""
    text = text[:limit].replace("`", "'").replace("@", "@​").replace("\n", " ")
    return text.replace("#", "#​")


def reply(verdict, login, catch, best, best_by):
    """The robot's answer to a player."""
    robot = score(catch["code"])
    if not verdict["ok"]:
        return (f"Not this time, {login}: `{safe(verdict['reason'])}`\n\nThe program has to print the first {CHECK} "
                f"terms of {catch['id']} and stop. Fix it and comment again.")
    if verdict["record"]:
        return (f"Caught it, {login}! {verdict['tokens']} tokens, the new record for {catch['id']} "
                f"(the robot needed {robot}). You're on the [Trophy Wall]({REPO}/tree/{BRANCH}#trophy-wall).")
    holder = f"{best_by}'s" if best_by else "the robot's"
    return (f"Right answer, {login}: all {CHECK} terms match, in {verdict['tokens']} tokens. The record is "
            f"{holder} {best}, so it has to be shorter than that to make the wall.")


def challenge_text(c):
    shown = ", ".join(map(str, c["terms"]))
    return (f"<!-- fresh-catch: {c['id']} -->\n"
            f"Trawl made up this sequence on {c['date']}, and no 8 of its terms in a row appear anywhere in the OEIS:\n\n"
            f"**{shown}, ...**\n\n"
            f"**Out-fish the robot:** comment a Trawl program that prints the first {CHECK} terms (only 20 are shown "
            f"here) in fewer than **{score(c['code'])} tokens**, the length of the robot's own answer key. Put it in a "
            f"code block that starts with ```` ```trawl ````. A robot runs it within a few minutes, and the shortest "
            f"one goes on the [Trophy Wall]({REPO}/tree/{BRANCH}#trophy-wall).\n\n"
            f"Comments don't count as tokens, so explain your trick. `use stdlib` is fine. Try programs in the "
            f"[playground](https://connabyss.github.io/trawl/) first. No signup, no claiming: everyone plays at once.\n\n"
            f"Stuck? The rule hides in the answer key ([{c['id']}.trawl]({REPO}/blob/{BRANCH}/catches/{c['id']}.trawl)), "
            f"and [OEIS has nothing]({oeis_link(c['terms'])}) that runs 8 terms the same way. This issue closes "
            f"itself when a newer catch needs the room ({OPEN} are open at once).")


def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    if data is not None:
        cmd += ["--input", "-"]
    r = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                       capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout) if r.stdout.strip() else None


def open_challenge(repo, out, api=gh):
    """Open an issue for the newest night's best catch; close the oldest ones so at most OPEN stay open."""
    catches = load(out / "catches.jsonl")
    wall = load_wall(out)
    if not catches:
        return None
    top = [c for c in catches if c["date"] == catches[-1]["date"]][0]
    try:
        api(f"repos/{repo}/labels", "-X", "POST", "-f", f"name={LABEL}", "-f", "color=0c2c1f",
            "-f", "description=A Fresh Catch challenge: out-fish the robot")
    except subprocess.CalledProcessError:
        pass  # the label is already there
    issues = api(f"repos/{repo}/issues?labels={LABEL}&state=all&per_page=100") or []
    if any(f"<!-- fresh-catch: {top['id']} -->" in (i.get("body") or "") for i in issues):
        return None  # never two issues for one catch
    still = sorted((i for i in issues if i["state"] == "open"), key=lambda i: i["number"])
    for old in still[:max(0, len(still) - OPEN + 1)]:
        m = re.search(r"<!-- fresh-catch: (\S+) -->", old.get("body") or "")
        w = wall.get(m.group(1)) if m else None
        note = (f"Closing to make room for a new catch. Final record: {w['tokens']} tokens by {w['login']}."
                if w else "Closing to make room for a new catch. Nobody out-fished the robot on this one.")
        api(f"repos/{repo}/issues/{old['number']}/comments", "-X", "POST", "-f", f"body={note}")
        api(f"repos/{repo}/issues/{old['number']}", "-X", "PATCH", "-f", "state=closed", "-f", "state_reason=completed")
    made = api(f"repos/{repo}/issues", "-X", "POST", data={
        "title": f"Fresh Catch {top['id']}: out-fish the robot", "body": challenge_text(top), "labels": [LABEL]})
    return made["number"] if made else None


def load(path):
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load_wall(out):
    p = Path(out) / "wall.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def catch_cmd(args):
    out = Path(args.out)
    log = out / "catches.jsonl"
    old = load(log)
    if any(c["date"] == args.date for c in old):
        print(f"already caught on {args.date}, nothing to do")
        return 0
    oeis = Oeis.load(args.oeis)
    if oeis.count < MIN_ENTRIES:
        sys.exit(f"~ the OEIS file has only {oeis.count:,} entries; it looks cut short, so no catch tonight")
    new = night(oeis, args.date, [c["terms"] for c in old])
    if not new:
        sys.exit("~ nothing fresh tonight: every program was dull or already in the OEIS")
    (out / "catches").mkdir(parents=True, exist_ok=True)
    for i, c in enumerate(new, 1):
        c.update(id=f"{args.date}-{i}", date=args.date, oeis_count=oeis.count, oeis_sha256=oeis.sha256)
        (out / "catches" / f"{c['id']}.trawl").write_text(program_file(c), encoding="utf-8")
        print(f"{c['id']}: {', '.join(map(str, c['terms'][:10]))}, ... | {c['rule']} | agrees {c['agrees']} {c['relative']}")
    with log.open("a", encoding="utf-8") as f:
        for c in new:
            f.write(json.dumps(c, sort_keys=True) + "\n")
    (out / "README.md").write_text(page(old + new, load_wall(out)), encoding="utf-8")
    return 0


def judge_cmd(args):
    """Read the issue_comment event, judge the program in it, write the verdict as JSON. Touches nothing else."""
    event = json.loads(Path(args.event).read_text(encoding="utf-8"))
    out = Path(args.out)
    m = re.search(r"<!-- fresh-catch: (\S+) -->", event["issue"].get("body") or "")
    code = submission(event["comment"].get("body") or "")
    verdict = {"skip": True}
    player = event["comment"].get("user") or {}
    if m and code is not None and player.get("type") != "Bot" and event["issue"].get("state") == "open":
        catch = next((c for c in load(out / "catches.jsonl") if c["id"] == m.group(1)), None)
        if catch is not None:
            wall = load_wall(out)
            best = wall.get(catch["id"], {}).get("tokens", score(catch["code"]))
            v = judge(code, catch, best)
            login = event["comment"]["user"]["login"]
            v.update(skip=False, id=catch["id"], login=login, url=event["comment"]["html_url"],
                     robot=score(catch["code"]), best=best,
                     text=reply(v, login, catch, best, wall.get(catch["id"], {}).get("login")))
            verdict = v
    Path(args.verdict).write_text(json.dumps(verdict), encoding="utf-8")
    print(json.dumps(verdict, indent=1))
    return 0


def record_cmd(args):
    """Put a winning verdict on the Trophy Wall (wall.json and the page), if it still beats the record."""
    out = Path(args.out)
    v = json.loads(Path(args.verdict).read_text(encoding="utf-8"))
    if v.get("skip") or not v.get("record"):
        return 0
    wall = load_wall(out)
    best = wall.get(v["id"], {})
    if v["tokens"] >= best.get("tokens", v["robot"]):
        # another winner landed between this program's judging and now: tell the player the truth
        v["record"] = False
        v["text"] = (f"Right answer, {v['login']}: all {CHECK} terms match, in {v['tokens']} tokens. But "
                     f"{best.get('login', 'someone')} got there first with {best.get('tokens')}, so the record moved "
                     f"while yours was being checked. Shave a token and try again!")
        Path(args.verdict).write_text(json.dumps(v), encoding="utf-8")
        print("someone beat it first, nothing to record")
        return 0
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", v["login"]) or not v["url"].startswith(REPO + "/issues/"):
        sys.exit("~ that verdict doesn't look like one the judge wrote")
    wall[v["id"]] = {"tokens": v["tokens"], "robot": v["robot"], "login": v["login"], "url": v["url"]}
    (out / "wall.json").write_text(json.dumps(wall, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (out / "README.md").write_text(page(load(out / "catches.jsonl"), wall), encoding="utf-8")
    print(f"on the wall: {v['id']} {v['tokens']} tokens by {v['login']}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("catch", help="tonight's catches")
    c.add_argument("--oeis", required=True, help="oeis.org/stripped.gz, downloaded")
    c.add_argument("--out", required=True, help="a checkout of the fresh-catch branch (or an empty folder)")
    c.add_argument("--date", default=dt.datetime.now(dt.timezone.utc).date().isoformat())
    o = sub.add_parser("challenge", help="open the newest catch's challenge issue")
    o.add_argument("--out", required=True)
    o.add_argument("--repo", required=True)
    j = sub.add_parser("judge", help="judge the program in an issue comment")
    j.add_argument("--event", required=True)
    j.add_argument("--out", required=True)
    j.add_argument("--verdict", required=True)
    r = sub.add_parser("record", help="put a winning verdict on the Trophy Wall")
    r.add_argument("--out", required=True)
    r.add_argument("--verdict", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "catch":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
            sys.exit("~ --date must look like 2026-12-10")
        return catch_cmd(args)
    if args.cmd == "challenge":
        print(f"challenge issue: {open_challenge(args.repo, Path(args.out))}")
        return 0
    if args.cmd == "judge":
        return judge_cmd(args)
    return record_cmd(args)


if __name__ == "__main__":
    sys.exit(main())
