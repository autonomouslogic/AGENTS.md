---
name: agents-sync
description: Sync the shared AGENTS.md into local git repos with the agents_sync.py script, resolve conflicts and repeated rules against project-specific rules, and commit it on a branch. Use when the user asks to sync, update or push the shared AGENTS.md to one or more repos, or to check a repo's AGENTS.md against the shared one. Works with any git host. Pushes or opens PRs/MRs only when the user asks.
---

# agents-sync

This skill syncs the shared block from `AGENTS.base.md` into local git
checkouts. The script does the mechanical work. You review the result and
make the commit.

## Setup

This skill lives in the agents.md repo at `skill/agents-sync/SKILL.md`. Get
two more files from the same repo and ref:

- `skill/agents-sync/agents_sync.py`
- `AGENTS.base.md`

Use the raw form of the GitHub URL, `https://raw.githubusercontent.com/<owner>/<repo>/<ref>/<path>`.
For example, if this file is at
`https://github.com/autonomouslogic/AGENTS.md/blob/main/skill/agents-sync/SKILL.md`,
the script is at `https://raw.githubusercontent.com/autonomouslogic/AGENTS.md/main/skill/agents-sync/agents_sync.py`.
If the user names a local agents.md checkout, copy the two files from that
checkout instead of fetching them.
If the raw URL fails, for example with 404 on a private repo, fetch the same
path with an authenticated GitHub client, such as `gh api`. This is the only
exception to the GitHub-tools rule below.

Get the time of the agents.md repo's latest commit on `main`. The script
writes it into the synced block, so readers can see how old the shared rules
are. Fetch it from the GitHub API:
`https://api.github.com/repos/autonomouslogic/AGENTS.md/commits/main`. Read
`commit.committer.date` from the JSON. It looks like `2026-12-17T09:58:59Z`.
If the user names a local agents.md checkout, run
`git -C <checkout> log -1 --format=%cI main` instead.

Save both files in a new, empty scratch directory outside the target repo. Do
not add them to the repo. Run the script with `python3 -I`. Read its docstring
for the options. This document calls the scratch directory `$SCRATCH`, the
script `$SCRATCH/agents_sync.py`, and the commit time `$SOURCE_DATE`.

## Steps

1. **Pick the targets.** Use the repo the user names, or the current repo.
   Process each repo separately.

2. **Check the working tree.** Run `git status` in the target. If `AGENTS.md`
   has uncommitted changes, stop. Ask the user before you overwrite anything.

3. **Preview.** Run:
   ```
   python3 -I "$SCRATCH/agents_sync.py" --source "$SCRATCH/AGENTS.base.md" --source-url https://github.com/autonomouslogic/AGENTS.md --source-date "$SOURCE_DATE" --dry-run --json <target>
   ```
   Read the report. Note `overlaps`. These are project headings that also
   exist in the shared file.

4. **Apply.** Run the same command without `--dry-run`, using the same
   `--source-url` and `--source-date` values. Do not stop if the report says
   `unchanged`. Steps 5 and 6 can still change the file.

5. **Remove shared rules that contradict the project.** Read the target's
   `AGENTS.md` outside the `BEGIN shared AGENTS.md` and `END shared AGENTS.md`
   markers. This is the project's own content. Check every heading, not only
   the overlapping ones. For each shared rule that conflicts with a project
   rule, delete the conflicting shared text from the shared block. The
   project's rule wins. Do not ask the user.

6. **Remove project rules the shared block covers.** Go through the project's
   rules outside the markers. If the shared block already states a rule,
   delete the project's copy. The shared block keeps it. If a project rule
   adds a detail the shared block lacks, keep only that detail. Delete any
   heading that is left empty.

7. **Verify.** Run `git status` and `git diff`. Only `AGENTS.md` should change.
   If anything else changed, stop and report the problem. If the apply step
   reported `unchanged` and steps 5 and 6 changed nothing, tell the user there
   is nothing to commit and stop.

8. **Commit on a branch.** Do not commit to the default branch.
   ```
   git switch -c agents-md-sync   # if the branch already exists, switch to it instead
   git add AGENTS.md
   git commit -m "chore: Sync shared AGENTS.md"
   ```

9. **Hand off.** Tell the user the branch name. Unless the user asks you to
   push, give the exact push command for their host, for example
   `git push -u origin agents-md-sync`, and do not run it. Unless the user asks
   you to open a PR or MR, do not open one.

## Rules

- Edit the shared block only to delete lines that conflict with the project
  (step 5). Change other shared text in `AGENTS.base.md` in the agents.md repo
  instead. The next sync rewrites the block, so run step 5 after every sync.
- Delete project content only in step 6, and only when the shared block
  covers it.
- If the user asks you to open a PR automatically, mention the source,
  `https://github.com/autonomouslogic/AGENTS.md`, in the PR description.
- Do not use GitHub-specific tools, such as GitHub Actions or the GitHub API,
  for the sync itself. The repos can be on any host. Fetching the two files
  and the commit time from the agents.md repo is the only exception.
