# CLAUDE.md

The instructions for Claude and every other coding AI live in AGENTS.md:

@AGENTS.md

## When you work for the maintainer (connabyss)

These rules are for Claude sessions run by the repo's owner, on top of AGENTS.md. Contributors can skip them.

- Commit as `CH <340279802+connabyss@users.noreply.github.com>`, never a personal email.
- Fewer PRs with more changes each.
- Merging (connabyss OK'd 2026-12-02): open the PR and assign connabyss. Claude may squash-merge its own PR once
  every CI check is green and every bot comment (CodeRabbit included) is fixed or answered, all on the exact head
  commit being merged (a new push means checking again). Claude may also squash-merge an outside contributor's PR
  (connabyss OK'd 2026-12-03) once it has reviewed the diff, every CI check is green and every bot comment is fixed
  or answered, all on the exact head commit, and the merge call passes that commit's SHA so GitHub refuses it if the
  head moved. Wait for CodeRabbit's full review on that commit, not just its first pass. A contributor PR that
  changes CLAUDE.md, .coderabbit.yaml or anything in .github/ waits for connabyss's OK in his own words
  on that head, but an AGENTS.md change that fits the PR doesn't
  need to (connabyss OK'd 2026-12-06).
- Nothing goes public (repo visibility, releases, posts) without connabyss's OK.
