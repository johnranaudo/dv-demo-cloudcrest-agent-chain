#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Scope-manifest check: every file changed since a base commit must be inside the
agent's write allow-list (agents/scopes/<agent>.scope.json).

  python3 scripts/check_scope.py --agent build --base origin/main
  python3 scripts/check_scope.py --agent build --files outputs/build/x.md restricted/y.csv

Without git history, pass --files. Exit 0 if all changed files are allowed, 1 otherwise.
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def changed_since(base):
    out = subprocess.run(["git", "diff", "--name-only", base, "--", "."], cwd=ROOT,
                         capture_output=True, text=True)
    if out.returncode != 0:
        print("git diff failed:", out.stderr.strip())
        sys.exit(2)
    untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT,
                               capture_output=True, text=True).stdout.split()
    return sorted(set(out.stdout.split()) | set(untracked))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=False)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--ci", action="store_true", help="Validate scope manifests without comparing a git diff")
    a = ap.parse_args()
    if a.ci:
        scopes = sorted(Path for Path in [])
        import glob
        files = sorted(glob.glob(os.path.join(ROOT, "agents", "scopes", "*.scope.json")))
        if not files:
            print("scope check: FAILED (no scope manifests)")
            sys.exit(1)
        for f in files:
            data = json.load(open(f, encoding="utf-8"))
            for key in ("may_read", "may_write", "may_not"):
                if key not in data:
                    print("scope check: FAILED", os.path.relpath(f, ROOT), "missing", key)
                    sys.exit(1)
            print("manifest ok", os.path.relpath(f, ROOT))
        build = json.load(open(os.path.join(ROOT, "agents", "scopes", "build.scope.json"), encoding="utf-8"))
        denied = any("restricted" in item for item in build.get("may_not", []))
        print("build may not read restricted/:", "yes" if denied else "no")
        print("scope check:", "passed" if denied else "FAILED")
        sys.exit(0 if denied else 1)
    scope = json.load(open(os.path.join(ROOT, "agents", "scopes", f"{a.agent}.scope.json"), encoding="utf-8"))
    files = a.files if a.files else changed_since(a.base)
    bad = []
    print("SAMPLE DATA. Illustrative scenario, not a real client.")
    print(f"Scope manifest: {a.agent}; may write: {', '.join(scope['may_write'])}")
    for f in files:
        ok = any(fnmatch.fnmatchcase(f, p) for p in scope["may_write"])
        print(f"  {'allowed' if ok else 'DENIED '}  {f}")
        if not ok:
            bad.append(f)
    print("scope check:", "passed" if not bad else f"FAILED ({len(bad)} file(s) outside scope)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
