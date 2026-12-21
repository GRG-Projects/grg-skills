---
name: develop
description: Implement a feature or bug fix in the current repository test-first, by clarifying the task, reusing existing code, writing failing tests, coding to the pre-commit style, pruning what the task does not need, and updating affected tutorials and API-change notes. Use when asked to add, fix or change code.
metadata:
  invokes: project python-env editable-install clarify develop/todo develop/reuse develop/module-functions develop/public-api test-design code-style prune laconic-docstrings no-obvious-comments check-tutorials tutorial-prose api-changes code-map
---

# Develop

## Invokes
- `project` (invoke skill `project`): first; skip every skill in `$SKIP` and report it as skipped.
- `python-env` (invoke skill `python-env`): first, before any Python command; prefix every `python`, `pytest`, `pre-commit`, `ruff`, `mypy` and `codespell` command, including those in profile sections, with its RUN.
- `editable-install` (invoke skill `editable-install`): after `python-env`, when `$PKG` does not import from the checkout or an import or build fails; never install any other way.
- `clarify` (invoke skill `clarify`): first; no code until requirements have nothing open.
- `todo` (read `todo/SKILL.md`): after `clarify`; one item per requirement and per step below, kept current to the end.
- `reuse` (read `reuse/SKILL.md`): per requirement, before writing code.
- `module-functions` (read `module-functions/SKILL.md`): `write` mode while writing any method in a class.
- `public-api` (read `public-api/SKILL.md`): `write` mode while writing any function, nested `def`, or import of a private name.
- `test-design` (invoke skill `test-design`): `write` mode before the code; its budgets after.
- `code-style` (invoke skill `code-style`): rules while writing; `fix` mode after `prune`.
- `prune` (invoke skill `prune`): `apply` mode on your diff with the `clarify` requirements.
- `laconic-docstrings` (invoke skill `laconic-docstrings`): rules while writing docstrings; `apply` mode on your diff after `prune`.
- `no-obvious-comments` (invoke skill `no-obvious-comments`): rules while writing comments; `apply` mode on your diff after `laconic-docstrings`.
- `check-tutorials` (invoke skill `check-tutorials`): `update` mode on your diff.
- `tutorial-prose` (invoke skill `tutorial-prose`): rules while writing tutorial text; `apply` mode on your diff after `check-tutorials`.
- `api-changes` (invoke skill `api-changes`): `write` mode on your diff.
- `code-map` (invoke skill `code-map`): after adding a public function or parameter.

## Steps
1. Run `project`, then `clarify`; ask its open questions and wait. Then create the `todo` list.
2. Apply the profile's `develop` section entries for step 2, then run `reuse` per requirement and follow its decision.
3. Red: run `test-design` in `write` mode; the new tests must fail for the expected reason.
4. Green: write the smallest code that makes them pass, to the `code-style`, `laconic-docstrings`, `no-obvious-comments` and `tutorial-prose` rules, `module-functions` and `public-api` in `write` mode, and the rules the profile's `develop` section names. Change a test only when the test itself is wrong, and say so.
5. Run `prune` in `apply` mode, `laconic-docstrings` and `no-obvious-comments` in `apply` mode, then `code-style` in `fix` mode on changed files.
6. Run `check-tutorials` in `update` mode, `tutorial-prose` in `apply` mode, `api-changes` in `write` mode, then the profile's `develop` section entries for step 6.
7. Run the changed modules' tests: `python -m pytest -q --durations=0 <test files>`. All pass, each test is within its `test-design` budget, and no warning is left beyond the `pyproject.toml` ignores (`test-design` rule 8; never add an ignore).
8. Added a public function or parameter: run `code-map`.

## Output
Final todo list, requirements, red then green test output, changed files, reuse decision, public-api lines, prune `Size` and `Ask` lines, docstring result, comment result, style result, tutorial, tutorial-prose and API-change results, profile section results.
