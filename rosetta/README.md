# Rosetta Code

[Rosetta Code](https://rosettacode.org/wiki/Category:Trawl) shows the same task solved in hundreds of languages.
These are Trawl's solutions, each one checked twice before it goes on the wiki.

Each task is three files with the same name in `solutions/`:

- `<task>.trawl`: the solution, run through the real engine (`trawl run`, or `trawl fast` for a long search, when the `.md` says `<!-- engine: fast -->`)
- `<task>.md`: a line or two for the wiki, above the code
- `<task>.py`: an independent answer in plain Python, sharing no code with Trawl

```
python rosetta/check.py                # every solution: Trawl's output == plain-Python output, exactly
python rosetta/check.py --wiki out     # the same, and paste-ready wiki text for each one in out/
```

`python -m pytest --all` runs it too (CI does), so a change that alters a posted answer fails the build.

The tool that pulls Rosetta's task list and ranks what fits Trawl lives in the Past Forever repo:
[past-forever/rosetta](https://github.com/connabyss/past-forever/tree/main/rosetta), with the ranked list in its
`CANDIDATES.md`. A solution goes in only when Trawl is genuinely good at the task: integer sequences, digits in any
base, divisors and primes, searches, loops that come back around (`echo`), and backtracking (`wave` / `want`).

Nothing here posts to Rosetta Code. A person pastes the text and solves the site's captcha.
