"""Coverage-guided fuzzer for the interpreter (Atheris, Google's libFuzzer for Python).

tests/fuzz.py throws random programs at both engines and compares them. This one watches which lines of the
interpreter each input reaches and keeps the inputs that reach new ones, so it digs into corners a random
generator rarely hits. The rule it checks: any input either runs or stops with a TrawlError (a "~" message).
Any other exception is a bug, and Atheris prints the input that caused it.

    pip install atheris
    python tests/fuzz_atheris.py -max_total_time=120      (any libFuzzer flag works; a find exits non-zero)

Half the inputs are raw text, the other half are made from real Trawl words, so the parser gets past the first
token most of the time. Not run by pytest (the file name doesn't start with test_).
"""
import io
import pathlib
import sys

import atheris

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

with atheris.instrument_imports():
    from trawl.interp import run_source
    from trawl.lang import TrawlError

STEPS = 2_000
WORLDS = 200
WORDS = ["0", "1", "2", "3", "7", "10", "-1", "100", "+", "-", "*", "/", "%", "=", "<", ">", "dup", "drop", "swap",
         "over", "rot", "depth", ".", ".s", "bury", "dig", "digsum", "altsum", "prime", "spf", "power", "fold",
         "drain", ".bed", "emit", "echo", "hush", "wave", "want", "more", "worlds", "sweep", "if", "else", "then",
         "[", "]", ":", ";", "w", '."', '"', "(", ")", "\n"]


def one_input(data):
    fdp = atheris.FuzzedDataProvider(data)
    if fdp.ConsumeBool():
        src = fdp.ConsumeUnicodeNoSurrogates(400)
    else:
        src = " ".join(WORDS[fdp.ConsumeIntInRange(0, len(WORDS) - 1)] for _ in range(fdp.ConsumeIntInRange(0, 60)))
    try:
        run_source(src, max_steps=STEPS, max_worlds=WORLDS, stream=io.StringIO())
    except TrawlError:
        pass  # a clean "~" refusal is a fine answer


def main():
    atheris.Setup(sys.argv, one_input)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
