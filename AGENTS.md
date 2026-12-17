<!-- BEGIN shared AGENTS.md (synced, edit the source instead) -->
## Start here
- Read the README first. It covers what the project is, how to use it, and its policies. Don't copy README content into this file.
- Keep this file current. If a change affects anything it describes, update it in the same change. Remove stale information. Don't append corrections.
- If you change user-facing behavior, update the README in the same change.

## Design
- **[YAGNI](https://en.wikipedia.org/wiki/You_aren%27t_gonna_need_it) (You Aren't Gonna Need It).** Build only what the current task needs. Don't add speculative abstractions, config options, parameters, or extension points for later. Delete dead code instead of keeping it in case it's needed later.
- **[DRY](https://en.wikipedia.org/wiki/Don't_repeat_yourself) (Don't Repeat Yourself).** Every piece of knowledge lives in one place. Before you write a helper, look for an existing one. Extract duplicated logic, but don't merge code that only looks alike and changes for different reasons.
- **[KISS](https://en.wikipedia.org/wiki/KISS_principle) (Keep It Simple, Stupid).** Choose the simplest design that works. Prefer plain functions and straight control flow over clever abstractions.
- **Always be refactoring.** Existing code isn't sacred. If the code you touch is wrong, confusing, or fights your change, rewrite that part instead of adding a workaround. Keep the refactor inside the area you're working in, and cover it with tests.
- **Short functions with few parameters.** Each function does one thing. If describing it needs the word "and", split it. Keep parameter lists to three or four at most. Group related values into a struct, or pass the config section instead of its fields.
- Split files that grow large or cover several concepts. Group related code into small, focused modules instead of appending to one big file. When you work in an oversized file, split it.

## Code style
- Write self-explanatory code. Sensible names are better than comments.
- Keep comments to a minimum. Add one only when a non-obvious operation is coming up or the logic is tricky. Don't restate what the code says.
- Don't reference planning documents or decision IDs in comments, such as "decision 16" or "Phase 2". Planning documents get deleted once a feature ships, so the pointer rots. If the reasoning matters, write the reasoning into the comment.
- Be concise everywhere.
- Don't end log messages with `...`.
- Don't add dependencies without a clear need.

## Tests and bugs
- When fixing a bug, write a test that reproduces it first. Confirm that it fails, then implement the fix and confirm that it passes.
- Don't run tests that need external credentials, cloud resources, or paid services without asking first.

## Commits
- Use Conventional Commits: `type: summary` or `type(scope): summary`.
- Use a single line. No body text, bullet points, or long explanations. Say what changed and why, briefly.
- Use the imperative mood and a capitalized summary, under 72 characters. For example: `fix: Retry requests on server errors`.
- Types: `feat` is a minor release. `fix` and `perf` are patch releases. `refactor`, `test`, `docs`, and `ci` don't release. `chore` covers tooling and dependency updates. Where automated release tooling is used, `!` or `BREAKING CHANGE` makes a major release. Check the repo's release config for anything else.
- Don't add co-author trailers, session links, or attribution lines.

## Breaking changes
- Changes that remove something, or alter behavior users rely on, need the maintainer's approval before you choose a commit type or open a PR.

## Pull requests
- Keep PRs focused. Don't include unrelated changes or drive-by reformatting.
- Run the test and lint commands before opening a PR. If you can't run one here (no Docker daemon, no credentials), say so in the PR description. Don't claim it passed.
- PR titles go into the release notes, so keep them short. Use the Conventional Commits prefix and the past tense, for example `fix: Fixed retry on server errors`. If the title says what was added or shown, drop the verb and name the thing: `feat: Settings page`.
- PR description: concise, no fluff. State the problem and the solution. Include evidence (test output, before and after). Assume the reader knows the existing code.
- Don't force-push unless the user asks for it specifically. Preserve branch history on PRs.
- Don't add attribution lines such as "Generated with ..." to PR descriptions or comments.
- When you open a PR at the user's request, watch its CI pipeline until it finishes.
- Reviews can arrive after you open a PR. Fix the real problems, reply to the comments, and resolve the threads you addressed.
- Never merge a PR yourself, never enable auto-merge, and don't approve PRs.

## Generated and vendored files
- Never hand-edit generated files. Change the generator, then regenerate.
- Don't edit lockfiles unless the change requires it. Dependency updates are normally handled by a dependency update bot, so don't bump versions by hand unless the change needs it.
- Vendored third-party code: don't edit or reformat it. Refresh it with the repo's update command.

## Writing
- Always write toward Simplified Technical English. It is a guide, not a strict standard, so follow it as closely as you can. Use terse, plain sentences in the active voice. Use one idea per sentence. Cut words that add nothing.
- Don't join clauses with semicolons. Write two sentences.
- Don't use em-dashes. Use a comma, parentheses, or a new sentence.
- Don't write lists of exactly three items for rhythm.
- Avoid AI-sounding prose. Skip "not just X but Y" constructions, filler openers and inflated wording. Write the way a person would.
- These rules apply to all text: comments, docs, log messages, commit messages, and PR comments.
<!-- END shared AGENTS.md -->

## Project-specific

This repo is the shared-AGENTS.md sync tool. Its own `AGENTS.md` is a sync target.

- Test and CI: `scripts/ci.sh`. Run it before every PR. It runs the unit
  tests, then syncs this repo into itself using `AGENTS.base.md`. It fails
  if the sync changes `AGENTS.md`. The GitHub Actions workflow in
  `.github/workflows/ci.yml` runs the same script. Run it locally to check.
- Unit tests only: `python3 -m unittest discover -s scripts -p "test_*.py" -v`
- Shared source: `AGENTS.base.md`. Edit that, not the block in `AGENTS.md`.
- Stdlib-only Python. Don't add dependencies.
- The sync script never commits. Commits are made by the agents-sync skill or by hand.
- Keep the scripts host-agnostic. No GitHub-specific tooling in `scripts/` or `skill/`.
- Use the Oxford comma in lists of three or more items. Write "tests, docs, and scripts".
- PR descriptions: say what changed and why. Don't use Problem, Solution, or Evidence sections.
- The sync script's usage lives in its docstring. Keep it there.

### Layout

```
AGENTS.base.md                     shared instructions (the source of truth)
AGENTS.md                          this repo's own instructions; a sync target
skill/agents-sync/agents_sync.py   sync script (stdlib only, never commits)
skill/agents-sync/SKILL.md         agent skill: preview, review, apply, commit
scripts/ci.sh                      CI entry point: tests, then self-sync check
scripts/test_agents_sync.py        unit tests for the script
.github/workflows/ci.yml           GitHub Actions workflow that runs scripts/ci.sh
```

### Limitations

- The overlap check reads every line that starts with `## `. A `## ` line
  inside a fenced code block counts as a heading.
- The script finds overlapping headings. It does not find contradictions.
  The skill finds contradictions by reading the text.
