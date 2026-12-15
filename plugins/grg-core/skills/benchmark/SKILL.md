---
name: benchmark
description: Time the functions a change claims to speed up, at the merge base and at HEAD, on this machine and on the user's other machines (Windows, macOS, Linux) reached over SSH or by a command the user runs, with the machine list asked once per repo and saved. Use when a change claims a speedup, when review finds such a claim, or when asked to benchmark a change on other platforms.
metadata:
  invokes: project python-env
---

# Benchmark

## Invokes
- `project` (invoke skill `project`): first, for `$PKG`, `$UPSTREAM` and `$BRANCH`.
- `python-env` (invoke skill `python-env`): first, before any Python command; prefix every `python`, `pytest`, `pre-commit`, `ruff`, `mypy` and `codespell` command, including those in profile sections, with its RUN.

## Steps
1. Run `project`, then `python-env`. ROOT = `git rev-parse --show-toplevel`; DIR = `ROOT/.agent-cache/benchmark`; HOSTS = `ROOT/.agent-cache/benchmark.md`. If `git check-ignore -q .agent-cache/x` fails, append `.agent-cache/` to `ROOT/.git/info/exclude`; never edit `.gitignore`. Copy `run_bench.py` from this skill's folder to DIR.
2. HOSTS missing, or the user asks to change machines: ask once for every machine to benchmark on, one row each: `platform` (`windows`, `macos`, `linux`), `access` (`local`; `ssh <user@host>`, which on Windows needs the OpenSSH server; or `manual`), `path` (the repo checkout there), `RUN` (the env prefix there, as `python-env` defines it) and `reinstall` (`yes` lets this skill install the base and head builds into that env and restore the original install after). Prefill the `local` row with this machine's platform, ROOT and the `python-env` RUN, and ask only its `reinstall`. Write HOSTS as `date: <YYYY-MM-DD>` and a markdown table with those 5 columns.
3. BASE = the first of `upstream/main`, `upstream/master`, `origin/main`, `origin/master` that `git rev-parse --verify` accepts; MB = `git merge-base BASE HEAD`; HEADSHA = `git rev-parse HEAD`. MB equals HEADSHA: stop with `Nothing committed to benchmark`. `git status --porcelain` lists a file in `git diff --name-only MB`: warn `uncommitted changes not benchmarked`. DIST = `[project] name` in `ROOT/pyproject.toml`; IMPORT = the last path part of $PKG.
4. For each function the claim names, or the user asks for (at most 3), write `DIR/bench_<name>.py`. Its `setup()` returns the call's arguments, built with `np.random.default_rng(0)` (no downloads, no files), at the input size the claim is about, else at a size where one call takes 10 to 100 ms. Its `run(*args)` makes one call to the public entry point. If the entry point is new in the diff, `run` calls it when `hasattr` finds it, else the function it replaces.
5. ARGS = `--base MB --head HEADSHA --dist DIST --pkg IMPORT --bench <bench file names>`. For each HOSTS row (report a `reinstall: no` row as `<platform>: skipped, no reinstall consent`):
   - `local`: `RUN python DIR/run_bench.py --repo ROOT ARGS`, with the bench files given as paths under DIR.
   - `ssh`: run `git bundle create DIR/head.bundle MB..HEAD` once, then `scp DIR/run_bench.py DIR/head.bundle DIR/bench_*.py <host>:`, then `ssh <host> "<RUN> python run_bench.py --repo <path> ARGS --bundle head.bundle --upstream https://github.com/$UPSTREAM --branch $BRANCH --remove-inputs"`.
   - `manual`: give the user the same files and the same command, to run on that machine from the folder holding the files; wait for the pasted `RESULT` line.
6. The driver's last stdout line is `RESULT <json>`. A row fails when `ssh` or `scp` exits non-zero or the driver prints `ERROR:`. Then quote its last 10 lines and ask whether the machine's access, path or RUN changed, with the options `update` (new values), `skip this time` and `remove`. Save `update` and `remove` to HOSTS, and retry an updated row once. Never retry `RESTORE FAILED:`; show the user the command it prints.
7. Never edit tracked files. Write only to DIR and HOSTS, and change only the envs a `reinstall: yes` row allows.

## Output
A markdown table `function | platform | base median | head median | speedup | verdict` (`faster`, `same` or `slower`, as the driver reports; `faster` and `slower` mean the 7 timings of each side do not overlap), then each skipped or failed row with its reason.
