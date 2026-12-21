# Generic

Fallback for any repo without its own profile. Each value is an instruction: derive it from the repo the first time a skill needs it.

| Key | Value |
| - | - |
| `NAME` | `[project] name` in `ROOT/pyproject.toml`, else the ROOT folder name |
| `PKG` | the directory holding `__init__.py` at `ROOT/<NAME with - as _>` or `ROOT/src/<same>` |
| `UPSTREAM` | `<owner>/<repo>` from `git remote get-url upstream`, else from `origin` |
| `BRANCH` | `git symbolic-ref --short refs/remotes/origin/HEAD` without `origin/`, else `main` |
| `TRIAGE_LABEL` | none |
| `DOCS` | the first of `docs/`, `doc/` that exists, else none |
| `TUTORIALS` | each of `examples`, `docs/examples`, `doc/examples` that exists, else none |
| `RELEASE_TAG` | `^v?[0-9]+\.[0-9]+\.[0-9]+$` |
| `API_NOTES` | the first of `CHANGES.rst`, `CHANGELOG.md`, `CHANGELOG.rst`, `HISTORY.rst`, `docs/changelog.rst` that exists, else none |
| `CLI_DIR` | the modules `[project.scripts]` in `pyproject.toml` points to, else none |
| `PEP3102_EXEMPT` | none |
| `PEP3102_CHECK` | none |
| `KWONLY` | none |
| `PARAM_ENTRY` | none |
| `KW_DECORATOR` | none |
| `ALIASES` | the `import <x> as <y>` aliases `git grep -h -E "^import [a-z_.]+ as " -- '<PKG>/*.py'` shows at least 3 times |
| `REUSABLE_INPUTS` | arrays, numbers, strings, paths and the package's own data classes |
| `EXPORTS` | the module's `__all__` if it has one, else the package `__init__.py` imports |
| `PUBLIC_HOMES` | the existing module whose functions take the same inputs, found through the code map |
| `CORE_DIRS` | the package's shared `utils`, `helpers` or `core` module, whichever exists |
| `OPTPKG` | the module's existing optional-import guard, else `pytest.importorskip` |
| `TEST_DATA` | synthetic inputs built in the test, or files already in the test directory; never downloads |
| `TEST_FILE` | the test file that already imports the module (`git grep -l -w <module>` in the pytest `testpaths`), else `test_<module>.py` beside the existing tests |
| `RNG` | `np.random.default_rng(<fixed seed>)` created inside the test |
| `COMMIT_LEN` | at most 72 chars |
| `COMMIT_CODES` | the prefixes the subjects of `git log -30 --format=%s` use; none when they use none |
| `COMMENT_FILES` | `*.py` (`#` comments) |
| `SKIP` | `develop/module-functions` |
| `PACKS` | none |

## api-changes
Add a bullet under the newest unreleased heading of $API_NOTES in the file's existing style; no such heading: report `entry needed` and create nothing.

## check-tutorials
none

## clarify
none

## code-style
none

## develop
none

## editable-install
A README or CONTRIBUTING command that installs the project in editable mode wins over the steps below; say so. EXTRAS = whichever of `dev`, `test`, `tests` exist in `[project.optional-dependencies]` of `ROOT/pyproject.toml`; no `pyproject.toml`: report `no pyproject.toml` and stop.
1. `RUN python -m pip uninstall -y $NAME` (not installed is fine).
2. `[build-system] requires` names Cython, numpy or meson-python (compiled build): `RUN python -m pip install` each of its entries, delete `ROOT/build` when it exists, then `RUN python -m pip install --no-build-isolation -e ".[<EXTRAS comma-joined>]"`. Otherwise `RUN python -m pip install -e ".[<EXTRAS comma-joined>]"`. Plain `.` when EXTRAS is empty.
3. `ROOT/.pre-commit-config.yaml` exists: `RUN pre-commit install`.
4. Check: `RUN python -c "import $PKG"`.

## pr-submit
none

## review
none

## test-design
none
