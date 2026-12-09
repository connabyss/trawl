# Security

Trawl compiles your programs to C and runs them on your machine (`trawl fast`, `trawl build`). So a bug that
lets a Trawl program escape into the generated C, or crash the compiler in a way that runs other code, matters.
Please tell us about one privately first, not in a public issue.

## How to report one

- Best: the **Report a vulnerability** button on the
  [Security tab](https://github.com/connabyss/trawl/security/advisories/new). Only the maintainer sees it.
- Or email connabyss.code@proton.me with "Trawl security" in the subject.

Say what you ran, what happened, and which commit you're on. A small `.trawl` program that shows it helps most.
You'll get an answer within a week, and credit in the fix if you'd like it.

## What happens after you report

1. Within 7 days: we confirm we got it and say whether we can reproduce the vulnerability.
2. Within 30 days: a fix on `main`, or a plain reason why it needs longer.
3. Then we disclose it: a GitHub security advisory that says what was wrong, who was affected and which commit
   fixed it, with your name if you want it. Please keep the details private until that advisory is out, or 90
   days after your report, whichever comes first.

## Check a release

Releases after 0.2.1 normally carry GitHub's build provenance, signed by Sigstore in `.github/workflows/publish.yml`.
The run signs only when its own commit is the tag's commit, so a release published while `main` had already moved
on has none (the run's log says so, and the verify command below fails). With the
[GitHub CLI](https://cli.github.com/):

```
gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml
```

A pass proves the file was built by this repo's `publish.yml` from the commit the attestation names (the
[attestations page](https://github.com/connabyss/trawl/attestations) lists them). It says where the file came from,
not that the code is free of bugs.

## Which versions get fixes

Only the newest code on `main`.

## What counts

- A Trawl program that makes the generated C do something its Trawl code doesn't say (like writing outside its
  own memory), or that injects its own C into the build.
- The playground running code from a shared link without you pressing Run.
- A workflow in this repo leaking a secret or running untrusted pull request code with write access.

Not a security hole: a Trawl program that loops forever or uses a lot of memory. That's math. The two engines
disagreeing on an answer is a bug, so open a normal issue for it.
