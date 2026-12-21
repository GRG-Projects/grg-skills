---
name: editable-install
description: Install the current project fresh in editable mode in the chosen Python environment with the one command sequence its profile gives (DIPY and polyxios build compiled extensions with their own flags, FURY uses extras), then prove the import comes from the checkout. Use when the package does not import from the checkout, after creating an environment, when an import or build fails, or when asked to install, reinstall or set up the project for development.
metadata:
  invokes: project python-env
---

# Editable install

Projects build differently (`--no-build-isolation`, build dependency groups, `spin`, extras), so a guessed `pip install -e .` often fails. Run only the profile's commands.

## Invokes
- `project` (invoke skill `project`): first, for `$PKG` and the profile's `editable-install` section.
- `python-env` (invoke skill `python-env`): before any command, for RUN.

## Steps
1. ROOT = `git rev-parse --show-toplevel`. Run `project`, then `python-env`. Section `none`: print `editable-install: none for $NAME` and stop.
2. Check: from a temp directory (never ROOT, which would put the checkout on `sys.path`), `RUN python -c "import $PKG; print($PKG.__file__)"`. A path under ROOT, the section's check passes, and the user did not ask to reinstall: print the path and stop.
3. Show the section's commands, each with its RUN prefix, and every file they delete. Run them in order from ROOT only after the user confirms. At the first failure quote the last 20 lines and stop; never try another install command.
4. Verify as in step 2, now it must pass. A path outside ROOT means another copy of `$PKG` shadows the checkout: report it and the uninstall command, never fix it silently.

## Never
`git clean`, `pip install .`, `pip install $PKG` (PyPI), `python setup.py develop`, `--user`, `--force-reinstall`, `conda install $PKG`, `sudo pip`, or an install outside the chosen env or into `base`.

## Output
`Editable: $PKG at <path> (RUN: <prefix>)`, then the commands run with their exit status.
