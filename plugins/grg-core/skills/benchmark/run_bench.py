"""Time functions at a base and a head commit in the current Python environment.

Usage: python run_bench.py --repo REPO --base SHA --head SHA --dist DIST --pkg PKG
       --bench bench_a.py [bench_b.py ...] [--bundle FILE --upstream URL --branch NAME]
       [--remove-inputs]

Each bench file defines ``setup()`` -> tuple of args and ``run(*args)``. The script
prints one line ``RESULT <json>``; errors go to stderr with exit 1; a failed restore
of the original install exits 2.
"""

import argparse
import importlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import sysconfig
import tempfile
import timeit
import urllib.parse
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True

REPEAT = 7
HEAD_REF = "refs/grg-bench/head"
SELF = os.path.abspath(__file__)


class BenchError(Exception):
    pass


def call(cmd, **kw):
    proc = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if proc.returncode:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-20:])
        raise BenchError(f"{' '.join(map(str, cmd))} failed:\n{tail}")
    return proc.stdout


def git(repo, *args):
    return call(["git", "-C", str(repo), *args])


def pip_install(*args):
    cmd = [sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--force-reinstall"]
    try:
        call([*cmd, "--no-build-isolation", *args])
    except BenchError:
        call([*cmd, *args])


def original_install(dist):
    try:
        d = importlib.metadata.distribution(dist)
    except importlib.metadata.PackageNotFoundError:
        return "absent", None
    text = d.read_text("direct_url.json")
    if text:
        info = json.loads(text)
        if info.get("dir_info", {}).get("editable"):
            path = urllib.parse.urlparse(info["url"]).path
            return "editable", urllib.request.url2pathname(path)
    return "version", d.version


def restore(dist, kind, value):
    if kind == "editable":
        pip_install("-e", value)
    elif kind == "version":
        pip_install(f"{dist}=={value}")
    else:
        call([sys.executable, "-m", "pip", "uninstall", "-y", "-q", dist])


def measure(bench, pkg):
    spec = importlib.util.spec_from_file_location("bench", bench)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    args = mod.setup()
    timer = timeit.Timer(lambda: mod.run(*args))
    timer.timeit(1)
    number, _ = timer.autorange()
    times = [t / number for t in timer.repeat(repeat=REPEAT, number=number)]
    print(json.dumps({"file": importlib.import_module(pkg).__file__, "times": times}))


def installed(file):
    paths = sysconfig.get_paths()
    f = Path(file).resolve()
    for key in ("purelib", "platlib"):
        try:
            f.relative_to(Path(paths[key]).resolve())
            return True
        except ValueError:
            pass
    return False


def verdict(base, head):
    if max(head) < min(base):
        return "faster"
    if min(head) > max(base):
        return "slower"
    return "same"


def run_side(repo, tmp, side, sha, a):
    git(repo, "worktree", "add", "--detach", str(tmp / side), sha)
    pip_install(str(tmp / side))
    out = {}
    for bench in a.bench:
        stdout = call(
            [sys.executable, SELF, "--measure", bench, "--pkg", a.pkg], cwd=tmp
        )
        res = json.loads(stdout.strip().splitlines()[-1])
        if not installed(res["file"]):
            raise BenchError(
                f"{a.pkg} imported from {res['file']}, not the installed {side} build"
            )
        out[Path(bench).stem.removeprefix("bench_")] = res["times"]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--measure")
    p.add_argument("--pkg", required=True)
    p.add_argument("--repo")
    p.add_argument("--base")
    p.add_argument("--head")
    p.add_argument("--dist")
    p.add_argument("--bench", nargs="+")
    p.add_argument("--bundle")
    p.add_argument("--upstream")
    p.add_argument("--branch")
    p.add_argument("--remove-inputs", action="store_true")
    a = p.parse_args()
    if a.measure:
        measure(a.measure, a.pkg)
        return 0
    for name in ("repo", "base", "head", "dist", "bench"):
        if not getattr(a, name):
            p.error(f"--{name} is required")

    repo = Path(a.repo).resolve()
    a.bench = [os.path.abspath(b) for b in a.bench]
    bundle = os.path.abspath(a.bundle) if a.bundle else None
    inputs = a.bench + [SELF] + ([bundle] if bundle else [])
    tmp = Path(tempfile.mkdtemp(prefix="grg-bench-"))
    kind, value = original_install(a.dist)
    code, results = 0, {}
    try:
        if bundle:
            have_base = subprocess.run(
                ["git", "-C", str(repo), "cat-file", "-e", f"{a.base}^{{commit}}"],
                capture_output=True,
            ).returncode == 0
            if not have_base and a.upstream:
                git(repo, "fetch", "-q", a.upstream, a.branch)
            git(repo, "fetch", "-q", bundle, f"HEAD:{HEAD_REF}")
        base = run_side(repo, tmp, "base", a.base, a)
        head = run_side(repo, tmp, "head", a.head, a)
        for name, b in base.items():
            h = head[name]
            results[name] = {
                "base": statistics.median(b),
                "head": statistics.median(h),
                "speedup": round(statistics.median(b) / statistics.median(h), 2),
                "verdict": verdict(b, h),
            }
    except BenchError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        code = 1
    finally:
        try:
            restore(a.dist, kind, value)
        except BenchError as e:
            print(f"RESTORE FAILED: {e}", file=sys.stderr)
            code = 2
        for side in ("base", "head"):
            if (tmp / side).exists():
                subprocess.run(
                    ["git", "-C", str(repo), "worktree", "remove", "--force", str(tmp / side)],
                    capture_output=True,
                )
        subprocess.run(["git", "-C", str(repo), "worktree", "prune"], capture_output=True)
        if bundle:
            subprocess.run(
                ["git", "-C", str(repo), "update-ref", "-d", HEAD_REF], capture_output=True
            )
        shutil.rmtree(tmp, ignore_errors=True)
        if a.remove_inputs:
            for f in inputs:
                try:
                    os.remove(f)
                except OSError:
                    pass
    if code:
        return code
    payload = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "results": results,
    }
    print("RESULT " + json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
