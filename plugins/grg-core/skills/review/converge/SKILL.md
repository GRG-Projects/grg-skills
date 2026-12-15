---
name: converge
description: Make repeated reviews of one branch or PR converge, by saving each review's action items with a snapshot of the reviewed code, then on the next review marking those items resolved, open or declined and limiting new findings to what changed since. Use when a branch or PR is reviewed again, or when asked why reviews keep finding new issues.
metadata:
  invokes: project
---

# Converge

## Invokes
- `project` (invoke skill `project`): first, for `$UPSTREAM`.

## Mode
`load` (start of `review`): find the earlier review. `save` (end of `review`): store this one.

## Steps
1. Run `project`. ROOT = `git rev-parse --show-toplevel`. If `git check-ignore -q .agent-cache/x` fails, append `.agent-cache/` to `ROOT/.git/info/exclude`; never edit `.gitignore`.
2. KEY and SNAP. A PR `<n>` the user named: KEY = `pr-<n>`; run `git fetch https://github.com/$UPSTREAM pull/<n>/head`, SNAP = `git rev-parse FETCH_HEAD`. The local branch (default diff): KEY = `git branch --show-current` with `/` replaced by `-` (`detached` when it prints nothing); SNAP = `git stash create` (a commit of the working tree; it changes no file and no stash list), or `git rev-parse HEAD` when that prints nothing. Any other named diff: print `First review (not tracked)` and skip the rest of this skill in both modes.
3. STATE = `ROOT/.agent-cache/review/<KEY>.md`; REF = `refs/grg-review/<KEY>`.
4. `load`: STATE missing, or `git rev-parse -q --verify REF` fails: print `First review`; there is no PRIOR. Else PRIOR = STATE's numbered items, and SINCE = the lines that `git diff -U0 REF SNAP` (PR) or `git diff -U0 REF` (local branch, against the working tree) adds or changes.
5. Mark each PRIOR item `[x]` (resolved) when its `verify` passes now, `[-]` (declined) when STATE already marks it so or the user said in this conversation they will not make it, else `[ ]` (open). Keep its number and text; never reword an open item into a new one.
6. Scope of new findings when PRIOR exists: any severity on a function, test, docstring or comment that SINCE touches, and on its callers and tests when the problem comes from that change; elsewhere `blocking` only. Never raise a `should` or `nit` on code the earlier review already saw, nor a finding a `[-]` item covers.
7. `save`: write STATE as the line `<!-- review key=<KEY> snap=<SNAP> date=<YYYY-MM-DD> -->` followed by every action item of this review with its marker, then run `git update-ref REF SNAP`. Overwrite both on every review.

## Output
`load`: `Prior review <short REF sha> (<date>): <r> resolved, <o> open, <d> declined`, or `First review`. `save`: STATE path.
