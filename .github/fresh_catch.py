"""Fresh Catch: every night, Trawl makes up integer sequences and keeps the ones the OEIS has never seen.

How a night goes (plain Python and Trawl's own interpreter, no AI):
  1. Download that day's copy of the whole OEIS (oeis.org/stripped.gz, the file the OEIS itself offers for
     download and updates daily). One download a night, nothing else: the OEIS asks robots not to use /search.
  2. Write small Trawl programs from a few shapes (a "river": x -> x + f(x); a "net": the numbers n where
     something holds), with the parts picked by a random number generator seeded with the date.
  3. Run each one with Trawl's reference interpreter and take its first 20 terms.
  4. Throw it back if it's dull (repeats, a straight line) or if ANY 8 terms in a row appear anywhere in the
     OEIS, in any entry, at any position.
  5. Keep the best 3 of the night: the ones an OEIS entry agreed with for the longest before splitting off
     (counted in digits, so matching big terms counts for more), at most 2 of one shape.

Each catch is dated in git (the `fresh-catch` branch) and ships with its Trawl program as the answer key, so it
can't be in the training data of any AI trained before that date. These are never submitted to the OEIS.

  python .github/fresh_catch.py --oeis stripped.gz --out DIR [--date YYYY-MM-DD]
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from trawl.interp import TrawlError, run_source  # noqa: E402

TERMS = 20          # terms each catch prints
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
    code = f": step {step} ;\n{start} {TERMS} [ swap dup . step swap 1 - ] drop drop\n"
    return {"family": "river", "rule": words, "code": code}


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
    code = (f": ok {t_code} ;\n0 1 bury\n"
            f"{first} 1 [ drop dup ok if dup . 1 dig 1 + 1 bury then 1 + 1 dig {TERMS} < ] drop drop\n")
    return {"family": "net", "rule": words, "code": code}


def terms_of(code):
    """First TERMS numbers the program prints, or None if it fails, runs too long or prints junk."""
    try:
        out, _ = run_source(code, max_steps=MAX_STEPS)
    except (TrawlError, RecursionError):
        return None
    try:
        nums = [int(t) for t in out.split()]
    except ValueError:
        return None
    return nums if len(nums) == TERMS else None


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
        """(k, A-number): the longest start of the sequence the OEIS has, and where."""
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
        if cand is None or cand["code"] in tried:
            continue
        tried.add(cand["code"])
        terms = terms_of(cand["code"])
        if terms is None or dull(terms) or tuple(terms) in seen or not oeis.fresh(terms):
            continue
        seen.add(tuple(terms))
        cand["terms"] = terms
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
    rel = (f"# Closest thing in the OEIS: {c['relative']} agrees for the first {c['agrees']} terms, then splits off.\n"
           if c["relative"] else "# Nothing in the OEIS even starts like this.\n")
    return (f"# Fresh Catch {c['id']}: {c['rule']}.\n"
            f"# Made by Trawl on {c['date']}. No 8 terms in a row of it were anywhere in the OEIS that day\n"
            f"# (checked against all {c['oeis_count']:,} entries of oeis.org/stripped.gz, sha256 {c['oeis_sha256'][:12]}).\n"
            f"{rel}"
            f"# Run it: pip install trawl-lang, then trawl run {c['id']}.trawl\n"
            f"{c['code']}")


def oeis_link(terms):
    return "https://oeis.org/search?q=" + ",".join(map(str, terms[:WINDOW]))


def page(catches):
    """README.md for the fresh-catch branch, newest night first."""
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
        "**Why it's useful:** an AI can't have memorized a sequence that was made after it was trained "
        "([models do fake OEIS tasks with memorized tables](https://arxiv.org/abs/2411.04372)). Give one only the "
        "terms and ask for the rule. Every catch is dated by its git commit, and its `.trawl` file is the answer key.",
        "",
        "Each line says how close the OEIS came: \"agrees with A###### for 6 terms\" means that entry starts the "
        "same way and then splits off. These are never submitted to the OEIS.",
        "",
    ]
    for date in sorted(nights, reverse=True):
        out += [f"## {date}", ""]
        for c in nights[date]:
            shown = ", ".join(map(str, c["terms"]))
            rel = (f"agrees with [{c['relative']}](https://oeis.org/{c['relative']}) for {c['agrees']} terms, then splits"
                   if c["relative"] else "nothing in the OEIS starts like it")
            out += [
                f"**{c['id']}**: {shown}, ...",
                "",
                f"Closest in the OEIS: {rel} ([search it yourself]({oeis_link(c['terms'])})). "
                f"Answer key: [{c['id']}.trawl](catches/{c['id']}.trawl)",
                "",
                "<details><summary>The rule (spoiler)</summary>",
                "",
                c["rule"][0].upper() + c["rule"][1:] + ".",
                "",
                "</details>",
                "",
            ]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--oeis", required=True, help="oeis.org/stripped.gz, downloaded")
    ap.add_argument("--out", required=True, help="a checkout of the fresh-catch branch (or an empty folder)")
    ap.add_argument("--date", default=dt.datetime.now(dt.timezone.utc).date().isoformat())
    args = ap.parse_args(argv)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        sys.exit("~ --date must look like 2026-12-10")
    out = Path(args.out)
    log = out / "catches.jsonl"
    old = [json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()] if log.exists() else []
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
    allc = old + new
    with log.open("a", encoding="utf-8") as f:
        for c in new:
            f.write(json.dumps(c, sort_keys=True) + "\n")
    (out / "README.md").write_text(page(allc), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
