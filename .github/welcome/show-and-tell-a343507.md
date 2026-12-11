[OEIS A343507](https://oeis.org/A343507) asks, for each n, for the least k with ((k+n)!)^2 dividing (2k)!. The first nine terms were found in 2021, up to a(9) = 2935782889, and the table stopped there for five years. In November 2026 three more were found with C searches and checked with separate code, and OEIS editors approved them on November 15: a(10) = 19295451536, a(11) = 91328826321, a(12) = 1490709825264.

{{a13}}

Trawl is a small stack language for this kind of search. The search in [examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) reproduces all three: about 8 minutes for a(10), 33 for a(11), and about 5 hours on 6 cores for a(12). On the same slice of the search it runs about 3x slower than the hand-written C and 8x faster than the same algorithm in plain Python ([docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)).

**Rerun a(8) yourself (a few seconds, Python 3.10+ and gcc or clang):**

```
git clone https://github.com/connabyss/trawl && cd trawl
pip install .
printf 'use a343507\n8 0 3000000000 search .\n' > examples/a8.trawl
trawl fast examples/a8.trawl        # 159329607
```

Change the 8 to any n up to 9 (a(9) takes a few minutes). Add `--receipt run.receipt` and anyone can recheck your run with `trawl verify run.receipt`.

The first open case, #40, is about the open problem itself. The family n = 8t^4 − 18t^2 + 6 makes n+1 to n+4 all factor into small pieces, and the claim is that it gives k = 4 for exactly 53 values of t below 2000 (`trawl fast examples/erdos727/run_k4.trawl`). That is a lead, not a proof. A rerun with your own code, or a reason the share must shrink to nothing, would both be worth posting. How cases work: [CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md).

**Cases so far:** {{cases_tally}}
