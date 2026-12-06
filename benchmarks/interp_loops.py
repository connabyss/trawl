"""Time the two interpreter loops from issue #54. Run with python -m benchmarks.interp_loops."""
from time import perf_counter

from trawl.interp import Sea
from trawl.lang import parse


def main():
    cases = [
        ("counter", "0 1 [ drop 1 + dup 3000000 < ] drop .", "3000000 "),
        ("word and seabed", ": bump 1 + ; 1 0 bury 0 1 [ drop bump 0 dig + dup 1500000 < ] drop bump .", "1500001 "),
    ]
    for name, source, expected in cases:
        program = parse(source)
        sea = Sea()
        start = perf_counter()
        result = sea.run(program)
        seconds = perf_counter() - start
        assert result == expected, (name, result)
        print(f"{name}: {seconds:.3f} s, {sea.steps:,} steps")


if __name__ == "__main__":
    main()
