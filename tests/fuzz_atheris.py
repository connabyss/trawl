"""Coverage-guided fuzzer for the interpreter (Atheris, Google's libFuzzer for Python).

tests/fuzz.py throws random programs at both engines and compares them. This one watches which lines of the
interpreter each input reaches and keeps the inputs that reach new ones, so it digs into corners a random
generator rarely hits. The rule it checks: any input either runs or stops with a TrawlError (a "~" message).
Any other exception is a bug, and Atheris prints the input that caused it.

    pip install atheris
    python tests/fuzz_atheris.py -max_total_time=120      (any libFuzzer flag works; a find exits non-zero)

Half the inputs are raw text, the other half are made from real Trawl words, so the parser gets past the first
token most of the time. Not run by pytest (the file name doesn't start with test_).

A program that runs longer than 2 seconds is skipped, not a find: SECURITY.md counts "loops forever or uses a lot
of memory" as math, not a bug. `power` is left out for the same reason: `10 [ 7 power ]` makes a number with
hundreds of millions of digits in ten steps, and one such multiplication can't be stopped halfway.
"""
import io
import pathlib
import signal
import sys

import atheris

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

with atheris.instrument_imports():
    from trawl import interp
    from trawl.interp import run_source
    from trawl.lang import TrawlError

interp._deep.inside = True  # run on this thread (no big-stack helper thread), so the 2-second alarm can stop it

STEPS = 2_000
WORLDS = 200
WORDS = ["0", "1", "2", "3", "7", "10", "-1", "100", "+", "-", "*", "/", "%", "=", "<", ">", "dup", "drop", "swap",
         "over", "rot", "depth", ".", ".s", "bury", "dig", "digsum", "altsum", "prime", "spf", "fold",
         "drain", ".bed", "emit", "echo", "hush", "wave", "want", "more", "worlds", "sweep", "if", "else", "then",
         "[", "]", ":", ";", "w", '."', '"', "(", ")", "\n"]


class TooLong(BaseException):  # BaseException: the interpreter's own error handling must not swallow it
    pass


def too_long(signum, frame):
    raise TooLong


def one_input(data):
    fdp = atheris.FuzzedDataProvider(data)
    if fdp.ConsumeBool():
        src = fdp.ConsumeUnicodeNoSurrogates(400)
    else:
        src = " ".join(WORDS[fdp.ConsumeIntInRange(0, len(WORDS) - 1)] for _ in range(fdp.ConsumeIntInRange(0, 60)))
    if "power" in src:
        return
    signal.setitimer(signal.ITIMER_REAL, 2)
    try:
        run_source(src, max_steps=STEPS, max_worlds=WORLDS, stream=io.StringIO())
    except TrawlError:
        pass  # a clean "~" refusal is a fine answer
    except TooLong:
        pass  # slow is math, not a bug (see the top of this file)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def main():
    signal.signal(signal.SIGALRM, too_long)
    atheris.Setup(sys.argv, one_input)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
