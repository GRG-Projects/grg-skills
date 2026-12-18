---
name: review
description: Review a diff, branch or PR the way a human reviewer does, by learning why each change exists, following its flow from entry point to output, then judging the code, its tests, duplicates, placement, style, unneeded code, tutorial impact, API-change notes, speedup claims and the checks the project profile adds, then lists prioritized action items with final, pre-checked fixes, and on a re-review checks those items instead of starting over. Use when asked to review code, a diff, a branch or a PR.
metadata:
  invokes: project review/converge develop/reuse develop/module-functions develop/public-api review/placement test-design code-style laconic-docstrings no-obvious-comments prune check-tutorials tutorial-prose api-changes benchmark
---

# Review

## Invokes
- `project` (invoke skill `project`): first; skip every skill in `$SKIP` and report it as skipped.
- `converge` (read `converge/SKILL.md`): `load` mode in step 1, `save` mode last.
- `reuse` (read `../develop/reuse/SKILL.md`): for each new function or class.
- `module-functions` (read `../develop/module-functions/SKILL.md`): `check` mode for each new method.
- `public-api` (read `../develop/public-api/SKILL.md`): `check` mode for each new function and each private name imported across modules.
- `placement` (read `placement/SKILL.md`): for each new or moved function.
- `test-design` (invoke skill `test-design`): `assess` mode for each changed function and its tests.
- `code-style` (invoke skill `code-style`): `check` mode on the changed files.
- `laconic-docstrings` (invoke skill `laconic-docstrings`): `check` mode on the diff's added or changed docstrings.
- `no-obvious-comments` (invoke skill `no-obvious-comments`): `check` mode on the diff's added or changed comments.
- `prune` (invoke skill `prune`): `report` mode, with the PR description or issue as requirements.
- `check-tutorials` (invoke skill `check-tutorials`): `report` mode on the diff.
- `tutorial-prose` (invoke skill `tutorial-prose`): `check` mode on the diff's added or changed tutorial prose.
- `api-changes` (invoke skill `api-changes`): `check` mode on the diff.
- `benchmark` (invoke skill `benchmark`): in step 6, when the change claims a speedup.

## Steps
1. Run `project`. Diff = what the user named. Otherwise `git diff MB`, MB = `git merge-base BASE HEAD`, where BASE is the first of `upstream/main`, `upstream/master`, `origin/main`, `origin/master` that `git rev-parse --verify` accepts; it includes uncommitted changes. Then run `converge` in `load` mode and keep to its scope rule.
2. Intent: read the PR description and linked issue (`gh pr view`, `gh issue view`) and state in one line what the change is for. Do not read files top to bottom.
3. Flows: list the entry points the change serves (public function, method, CLI). For each, trace entry -> callers and dispatch -> changed code -> output, error or saved state, reading code outside the diff as needed.
4. For each new or changed function on a flow, say why it exists (which flow, which requirement); if none, it is a `prune` finding. Then read it completely for wrong logic, unhandled empty, None or NaN input, and error paths. Run `reuse` on new ones, `placement` on new and moved ones, `module-functions` in `check` mode on new methods, and `public-api` in `check` mode on new functions and imports; when `public-api` and `placement` both flag a function as misplaced, report it once with `placement`'s target module.
5. Run `test-design` in `assess` mode on that function and its tests before moving to the next function.
6. Whole diff: `code-style` in `check` mode on `git diff --name-only --diff-filter=d MB` (or the named files), then `laconic-docstrings`, `no-obvious-comments`, `prune`, `check-tutorials`, `tutorial-prose`, `api-changes`, then the profile's `review` section. A speedup claim (an `OPT:` commit in `git log MB..HEAD`, or a PR description, issue, docstring or commit message calling a change faster): run `benchmark` on the functions it names.
7. Fixes are final, so a re-review only confirms them. Give the exact replacement code or command, never "consider" or "maybe". Check each fix against the rule that found it and against `code-style`, `laconic-docstrings`, `no-obvious-comments`, `tutorial-prose`, `prune` and `placement` rule 4. Put in the same item the callers, tests, tutorials and API-change entries the fix forces. Of two fixes that conflict, keep the one a requirement needs. A fix that needs the author's choice is an `Ask` line, not an action item. Report every finding in this pass; never hold one back for a later round.
8. Do not edit tracked files. Run `converge` in `save` mode last.

## Output
`converge` line, then intent line. Per flow: `Flow: <entry> -> ... -> <output>`, then its findings as `path:line: problem: fix`, logic and tests first, placement next. Then whole-diff findings: duplicates, style, wordy docstrings, obvious comments, unneeded code, tutorials, tutorial narration, API changes, the `benchmark` table, profile checks. None: `No findings`. Then `Ask: path:line: <question>` for each choice the author must make.
Last, `Action items`: earlier items first, with their numbers and `converge` markers, then new ones numbered on; one line per fix, merging findings one fix covers, ordered blocking, should, nit: `N. [ ] <severity>: path:line: <imperative fix>; verify: <command or check that proves it>`, with `[x]` for resolved and `[-]` for declined. None: `No action items`.
Severity: `blocking` = wrong logic, crash or wrong result on valid input, failing test, untested requirement or edge case, mock, tutorial `breaks`, profile-check `regression`, `benchmark` `slower` on any platform; `should` = duplicate, placement, public-api, module-functions, prune removal, missing or wrong API-change entry, tutorial `outcome`, tutorial narration (`tutorial-prose`), weak or slow test, `benchmark` `same` on every platform (fix: drop the claim or make it true); `nit` = style, docstring wording, comment.
