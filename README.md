# AGENTS.md

Keeps one shared `AGENTS.md` in sync across many git repos.

Paste this prompt into your agent, in the repo you want to sync:

```
Apply the skill at https://github.com/autonomouslogic/AGENTS.md/blob/main/skill/agents-sync/SKILL.md to this repo.
```

To use a local checkout of this repo, name its path in the prompt instead of
the URL.

The agent updates `AGENTS.md` and commits it to a new branch. You push the
branch and open the PR or MR.

## The shared base

[`AGENTS.base.md`](https://github.com/autonomouslogic/AGENTS.md/blob/main/AGENTS.base.md)
is a starting point for your agent instructions. It covers design, code
style, tests, commits, pull requests, and writing. Use it as is, or change
it for your own rules.

The sync script adds the base text to your repo's `AGENTS.md` as a separate
section, between two marker lines:

```markdown
<!-- BEGIN shared AGENTS.md (synced from https://github.com/autonomouslogic/AGENTS.md, latest commit 2026-12-17T09:58:59Z, edit the source instead) -->
## Commits
- Use Conventional Commits: `type: summary`.
...
<!-- END shared AGENTS.md -->

## Project-specific
- Test: `make test`
```

- If the repo has no `AGENTS.md`, the script creates one.
- If the repo already has one, the script adds the marked section above the
  existing content. Your content stays as it is.
- Each later sync replaces only the marked section. Edit your own rules
  outside the markers.
