"""SAMPLE DATA. Illustrative scenario, not a real client.

File-access gatekeeper. Every file an agent reads or writes goes through here.
The gatekeeper checks the agent's allow-list (agents/scopes/<agent>.scope.json)
and refuses anything outside it. Refusals raise AccessDenied so the caller can
log them as DENIED in the audit trail.
"""
import fnmatch
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class AccessDenied(PermissionError):
    def __init__(self, agent, path, mode):
        super().__init__(f"DENIED: {agent} may not {mode} {path}")
        self.agent, self.path, self.mode = agent, path, mode


def load_scope(agent):
    with open(os.path.join(ROOT, "agents", "scopes", f"{agent}.scope.json"), encoding="utf-8") as f:
        return json.load(f)


def _norm(path):
    p = os.path.normpath(path).replace(os.sep, "/")
    if p.startswith("/") or p.startswith(".."):
        return None
    return p


def _allowed(path, patterns):
    return any(fnmatch.fnmatchcase(path, pat) for pat in patterns)


def check(agent, path, mode):
    """Return True if allowed; raise AccessDenied otherwise."""
    scope = load_scope(agent)
    p = _norm(path)
    key = "may_read" if mode == "read" else "may_write"
    if p is None or not _allowed(p, scope.get(key, [])):
        raise AccessDenied(agent, path, mode)
    return True


def read(agent, path):
    check(agent, path, "read")
    with open(os.path.join(ROOT, _norm(path)), encoding="utf-8") as f:
        return f.read()


def write(agent, path, content):
    check(agent, path, "write")
    full = os.path.join(ROOT, _norm(path))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return path
