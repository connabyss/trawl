# Fresh Catch

Integer sequences that didn't exist yesterday. Every night a GitHub Action has [Trawl](https://github.com/connabyss/trawl) make up small programs, runs them, and keeps the ones the [OEIS](https://oeis.org) has never seen: no 8 terms in a row of a catch appear anywhere in that day's copy of all of it. No AI writes them; a random number generator seeded with the date picks the parts, and [the code is short](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py).

**Out-fish the robot.** Each night's best catch gets its own [challenge issue](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch). Comment a Trawl program, in a ```` ```trawl ```` block, that prints its first 30 terms (only 20 are shown) in fewer tokens than the robot's own answer key. A robot checks it within a few minutes, and the shortest one lands on the Trophy Wall below. Peeking at the answer key is allowed; the record to beat is its length.

**Why AIs should care:** an AI can't have memorized a sequence made after it was trained ([models do fake OEIS tasks with memorized tables](https://arxiv.org/abs/2411.04372)). Give one only the terms and ask for the rule. Every catch is dated by its git commit. These are never submitted to the OEIS.

## Trophy Wall

Nobody has out-fished the robot yet. [Be the first](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch+is%3Aopen).

## 2026-12-12

**2026-12-12-1**: 5, 11, 29, 59, 101, 131, 149, 203, 245, 299, 365, 419, 485, 539, 605, 659, 701, 731, 773, 827, ...

Closest in the OEIS: its first 7 terms appear in a row in [A107135](https://oeis.org/A107135), then it splits off ([search it yourself](https://oeis.org/search?q=5,11,29,59,101,131,149,203)). Answer key (22 tokens): [2026-12-12-1.trawl](catches/2026-12-12-1.trawl)

<details><summary>The rule (spoiler)</summary>

Start at 5, then x becomes x + 6 times the digit sum of x in base 5.

</details>

**2026-12-12-2**: 7, 9, 18, 27, 36, 45, 54, 56, 63, 70, 72, 79, 81, 90, 99, 108, 117, 126, 133, 142, ...

Closest in the OEIS: its first 7 terms appear in a row in [A029803](https://oeis.org/A029803), then it splits off ([search it yourself](https://oeis.org/search?q=7,9,18,27,36,45,54,56)). Answer key (37 tokens): [2026-12-12-2.trawl](catches/2026-12-12-2.trawl)

<details><summary>The rule (spoiler)</summary>

The numbers n >= 1 where the alternating digit sum of n in base 8 is a multiple of 7.

</details>

**2026-12-12-3**: 1, 4, 7, 13, 16, 25, 37, 58, 67, 73, 85, 97, 118, 124, 127, 133, 142, 178, 184, 202, ...

Closest in the OEIS: its first 6 terms appear in a row in [A048297](https://oeis.org/A048297), then it splits off ([search it yourself](https://oeis.org/search?q=1,4,7,13,16,25,37,58)). Answer key (38 tokens): [2026-12-12-3.trawl](catches/2026-12-12-3.trawl)

<details><summary>The rule (spoiler)</summary>

The numbers n >= 1 where n plus the square of its digit sum in base 4 is prime.

</details>

## 2026-12-11

**2026-12-11-1**: 9, 18, 27, 36, 45, 54, 63, 71, 72, 81, 90, 99, 108, 117, 126, 134, 143, 144, 153, 162, ...

Closest in the OEIS: its first 7 terms appear in a row in [A007954](https://oeis.org/A007954), then it splits off ([search it yourself](https://oeis.org/search?q=9,18,27,36,45,54,63,71)). Answer key (37 tokens): [2026-12-11-1.trawl](catches/2026-12-11-1.trawl)

<details><summary>The rule (spoiler)</summary>

The numbers n >= 1 where the alternating digit sum of n in base 8 is a multiple of 8.

</details>

**2026-12-11-2**: 2, 6, 10, 14, 22, 30, 34, 42, 50, 62, 74, 86, 94, 102, 110, 118, 126, 134, 150, 162, ...

Closest in the OEIS: its first 7 terms appear in a row in [A378458](https://oeis.org/A378458), then it splits off ([search it yourself](https://oeis.org/search?q=2,6,10,14,22,30,34,42)). Answer key (23 tokens): [2026-12-11-2.trawl](catches/2026-12-11-2.trawl)

<details><summary>The rule (spoiler)</summary>

Start at 2, then x becomes x + (the smallest prime factor of x) times (the digit sum of x in base 3).

</details>

**2026-12-11-3**: 9, 10, 15, 25, 26, 29, 41, 44, 58, 65, 68, 80, 83, 99, 100, 136, 170, 187, 194, 225, ...

Closest in the OEIS: its first 5 terms appear in a row in [A191911](https://oeis.org/A191911), then it splits off ([search it yourself](https://oeis.org/search?q=9,10,15,25,26,29,41,44)). Answer key (45 tokens): [2026-12-11-3.trawl](catches/2026-12-11-3.trawl)

<details><summary>The rule (spoiler)</summary>

The numbers n >= 2 where n plus its digit sum in base 8 is prime, and n plus its smallest prime factor plus 1 is prime.

</details>
