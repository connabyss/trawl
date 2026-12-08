# Trawl conformance programs

Each program below comes with exactly what it must print. Any engine that calls itself Trawl must print the same:
the reference interpreter (`trawl run`) and the native compiler (`trawl fast`) both run every one of them on every
build, in [tests/test_conformance.py](../tests/test_conformance.py). The rules they pin are in [SPEC.md](SPEC.md),
and the grammar is in [grammar.ebnf](grammar.ebnf).

How a case is checked:

- The program is saved as `program.trawl` in an empty folder and run with `trawl run program.trawl` and
  `trawl fast program.trawl`.
- What it prints must match the `output` block exactly, byte for byte. Lines that seem to end in a space really
  do: `.` prints a space after every number.
- A case with an `error` block must stop with a nonzero exit code, and the last line it writes to stderr must be
  that line. A stopped program prints no final newline, so its output is the `output` block without the block's
  last line break (or nothing, when there is no `output` block).
- Interpreter-only checks (the stuck-loop proof and the step limit, SPEC.md section 15) aren't here, because the
  native build skips them on purpose.

## T01. Numbers and arithmetic, read left to right

Spec: §2, §4. Postfix: each word works on the numbers already on the stack. `.` prints a number and a space; a newline ends the run.

```trawl
2 3 + 4 * .
```

```output
20 
```

## T02. Number literals

Spec: §1. Underscores group digits, a sign may lead, and `-0` is 0.

```trawl
1_000_000 1 + . +5 . -0 .
```

```output
1000001 5 0 
```

## T03. Whole numbers of any size

Spec: §2. No overflow: every value is an exact whole number.

```trawl
12345678901234567890 dup * .
```

```output
152415787532388367501905199875019052100 
```

## T04. Division rounds toward minus infinity

Spec: §2. `/` floors and `%` takes the sign of the divisor, so `a = (a b /) * b + (a b %)`.

```trawl
-7 2 / . -7 2 % . 7 -2 / . 7 -2 % .
```

```output
-4 1 -4 -1 
```

## T05. Comparisons give 1 or 0

Spec: §2, §4.

```trawl
3 5 < . 5 3 < . 4 4 = . 9 2 > .
```

```output
1 0 1 1 
```

## T06. Stack words

Spec: §3. `rot` brings the third number up; `fold` reverses the whole stack; `.s` prints it bottom first.

```trawl
1 2 3 rot .s drop drop drop 1 2 3 fold .s depth .
```

```output
<2 3 1> <3 2 1> 3 
```

## T07. over and swap

Spec: §3.

```trawl
3 4 over .s swap .s
```

```output
<3 4 3> <3 3 4> 
```

## T08. power

Spec: §4. `0 0 power` is 1, and a negative base keeps its sign on odd powers.

```trawl
3 4 power . 0 0 power . -2 3 power . 2 100 power .
```

```output
81 1 -8 1267650600228229401496703205376 
```

## T09. Digit sums in any base

Spec: §5. `digsum` and `altsum` read the digits of the absolute value.

```trawl
1234 10 digsum . 255 2 digsum . 1234 10 altsum . -1234 10 digsum .
```

```output
10 8 2 10 
```

## T10. Primes and factors

Spec: §4.

```trawl
97 prime . 91 prime . 1 prime . 91 spf . 12 factorings . 1 factorings .
```

```output
1 0 0 7 4 1 
```

## T11. Text and characters

Spec: §1, §6. Leading spaces after `."` are dropped. `emit` writes UTF-8.

```trawl
." hello sea" 10 emit 228 emit 8364 emit
```

```output
hello sea
ä€
```

## T12. Text can run over a line break

Spec: §1. A `."` text token runs to the next `"`, even on a later line.

```trawl
." two
lines" 1 .
```

```output
two
lines1 
```

## T13. Comments, and the `."` exception

Spec: §1. `#` starts a comment, except on a line that holds `."` text.

```trawl
# a comment line
1 . # trailing comment
." price #1" 2 .
```

```output
1 price #12 
```

## T14. A `#` comment can hide words

Spec: §1. Everything after `#` on a line without text is gone, words included.

```trawl
1 2 3 # . . .
.s
```

```output
<1 2 3> 
```

## T15. if, else, then

Spec: §7. `if` takes the flag off the stack; any nonzero number is true.

```trawl
1 if 10 else 20 then . 0 if 10 else 20 then . 5 if 7 then .
```

```output
10 20 7 
```

## T16. A loop checks the top without taking it

Spec: §7.

```trawl
5 [ dup . 1 - ] drop
```

```output
5 4 3 2 1 
```

## T17. A loop whose top starts at 0 never runs

Spec: §7.

```trawl
0 [ 99 . ] .
```

```output
0 
```

## T18. Words of your own, and recursion

Spec: §8.

```trawl
: sq dup * ;
: fact dup 2 < if drop 1 else dup 1 - fact * then ;
7 sq . 20 fact .
```

```output
49 2432902008176640000 
```

## T19. The newest definition wins, everywhere

Spec: §8. `b` was defined while `a` meant 1, but runs the newest `a`.

```trawl
: a 1 ; : b a ; : a 2 ; b .
```

```output
2 
```

## T20. The seabed

Spec: §9. Cells start at 0; `.bed` lists the nonzero ones in address order.

```trawl
42 7 bury 7 dig . 3 dig . 9 -1 bury .bed drain .bed
```

```output
42 0 {-1:9 7:42} {} 
```

## T21. echo and hush

Spec: §10. The second `echo` sees the picture it saw one echo ago.

```trawl
0 1 echo . 0 1 echo . 5 0 bury 0 1 echo . hush 0 1 echo .
```

```output
0 1 0 0 
```

## T22. echo finds a loop's length

Spec: §10. From 6, the 3n + 1 rule falls into 4, 2, 1: a loop of 3.

```trawl
: step dup 2 % if 3 * 1 + else 2 / then ;
6 0 bury
1 [ drop 0 dig step 0 bury 0 0 echo dup 0 = if drop 1 else . 0 then ] drop
```

```output
3 
```

## T23. Worlds: want rewinds

Spec: §11. Only the worlds where x squared leaves 2 after dividing by 7 are kept.

```trawl
1 9 wave dup dup * 7 % 2 = want . more
```

```output
3 4 
(9 worlds sank along the way)
```

## T24. Worlds: more keeps every world

Spec: §11. Every pair of guesses, in order.

```trawl
1 3 wave 2 4 wave * . more
```

```output
2 3 4 4 6 8 6 9 12 
(9 worlds sank along the way)
```

## T25. Worlds: aim keeps the lowest score

Spec: §11.

```trawl
3 1 4 wave dup . 3 - aim
```

```output
1 
(4 worlds sank along the way)
```

## T26. Pearls remember answers

Spec: §12.

```trawl
: fib dup 2 < if else dup 1 - fib swap 2 - fib + then ; pearl fib 90 fib . .pearls
```

```output
2880067194370816120 (91 pearls) 
```

## T27. sweep counts the nonzero answers

Spec: §13. The n below 100 with n^2 + 1 prime.

```trawl
: sq? dup * 1 + prime ;
1 100 sweep sq? .
```

```output
19 
```

## T28. A definition takes effect when the run reaches it

Spec: §8. A definition can sit inside another one; `b` exists once `a` has run.

```trawl
: a : b 1 ; 2 ;
a b . .
```

```output
1 2 
```

## T29. use reads the standard library

Spec: §8.

```trawl
use stdlib 1071 462 gcd . 10 fib .
```

```output
21 55 
```

## T30. Error: the stack runs out

Spec: §14.

```trawl
+
```

```error
~ the tide went out too far: `+` wanted 2 numbers, but the shore ran out
```

## T31. Error: dividing by zero

Spec: §14.

```trawl
7 0 /
```

```error
~ you tried to split 7 into zero pieces. the ocean refuses.
```

## T32. Error: output before an error stays printed

Spec: §14. The `2 ` printed before the error stays; no final newline is printed.

```trawl
1 2 . 3 0 % 4 .
```

```output
2 
```

```error
~ you tried to split 3 into zero pieces. the ocean refuses.
```

## T33. Error: base 1

Spec: §14.

```trawl
5 1 digsum
```

```error
~ base 1 has no digits. try 2 or more.
```

## T34. Error: a negative power

Spec: §14.

```trawl
2 -1 power
```

```error
~ tide numbers are whole: 2 to the power -1 would be a fraction
```

## T35. Error: a misspelled word

Spec: §14.

```trawl
flod
```

```error
~ program.trawl:1: nobody in the sea knows the word `flod`. did you mean `fold`?
```

## T36. Error: a missing space

Spec: §14.

```trawl
1 2 +.
```

```error
~ program.trawl:1: nobody in the sea knows the word `+.`. did you mean `+ .` (with a space)?
```

## T37. Error: a built-in can't be redefined

Spec: §8, §14.

```trawl
: dup 1 ;
```

```error
~ program.trawl:1: `dup` is a word of the sea itself. pick another name.
```

## T38. Error: an unclosed loop

Spec: §14.

```trawl
1 [ 2
```

```error
~ program.trawl:1: a `[` was opened and the sea never closed it
```

## T39. Error: every world sank

Spec: §11, §14.

```trawl
1 9 wave 0 want
```

```error
~ every world sank (9 of them). the sea has no answer.
```

## T40. `#` is an ordinary character on a line with text

Spec: §1. This line holds `."` text, so `#` is part of the word `a#b`, not a comment.

```trawl
: a#b 5 ; ." x " a#b .
```

```output
x 5 
```
