#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Local demo server for the Pilot 1 agent-chain dashboard. Binds to 127.0.0.1 only,
needs no network, no account and no API key.

  python3 scripts/demo_server.py            # http://127.0.0.1:8770/
  python3 scripts/demo_server.py --port 9000
"""
import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from mock import chain  # noqa: E402
from mock import trails  # noqa: E402
import sys as _s
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import render_slack  # noqa: E402

# Files the dashboard may display. The off-screen key (13-...) is deliberately absent.
VIEWABLE = {
    "review": "outputs/review/review-report.md",
    "recheck": "outputs/review/review-recheck.md",
    "fix": "outputs/build/build-v2/review-fix.md",
    "record": "gates/release-record.md",
    "00": "sample-data/00-chain-map-and-handoff-card.md",
    "01": "inputs/01-discovery-notes.md",
    "02": "sample-data/02-agent-charters.md",
    "03": "sample-data/03-discovery-agent-draft-backlog.md",
    "04": "gates/04-stories-gate-review.md",
    "05": "approved/05-approved-backlog.md",
    "06": "sample-data/06-unchecked-handoff-counterfactual.md",
    "07": "sample-data/07-build-v1.md",
    "08": "sample-data/08-build-v2.md",
    "10": "sample-data/10-test-results.md",
    "11": "gates/11-release-gate.md",
}



def _display(text, key=""):
    """Show current gate names and approvers on screen. Saved sample copies stay unchanged."""
    pairs = [
        ("Gate 2 send-back note", "Review gate rejection"),
        ("before Gate 2", "before the Review gate"),
        ("before Gate 1", "before the Spec gate"),
        ("Approved at Gate 1", "Approved at the Spec gate"),
        ("added at Gate 1", "added at the Spec gate"),
        ("Gate 1 review", "Spec gate review"),
        ("Gate 1: Discovery-to-stories handoff", "Spec gate: Specify handoff"),
        ("Gate 1", "Spec gate"),
        ("Gate 2", "Review gate"),
        ("Gate 3", "Review gate"),
        ("what the delivery lead takes forward", "what the Product Owner and Architect take forward"),
        ("needs the delivery lead's review", "needs the Tech Lead's review at the Review gate"),
        ("Sent to the delivery lead. Not passed to test.", "Flagged and forwarded to Verify. No Slack approval at Build."),
        ("gates/gate2-send-back-note.md", "Review gate rejection note"),
        ("Sent to the delivery lead for review. Not passed to build.", "Sent to the Spec gate for the Product Owner and Architect."),
        ("Waiting for the delivery lead's approval.", "Waiting for the Tech Lead at the Review gate. No Slack approval at Build."),
        ("Waiting for the delivery lead's approval of the test evidence.", "Forwarded to Review. The Tech Lead accepts verification evidence at the Review gate."),
    ]
    for a, b in pairs:
        text = text.replace(a, b)
    if key == "04":
        text = text.replace("Approver: Delivery lead, John Ranaudo", "Approvers: Product Owner (SAMPLE role) and Architect (SAMPLE role)")
        text = text.replace("Approver: John Ranaudo", "Approvers: Product Owner (SAMPLE role) and Architect (SAMPLE role)")
    if key == "05":
        text = text.replace("Approved at the Spec gate by: Delivery lead, John Ranaudo", "Approved at the Spec gate by: Product Owner (SAMPLE role) and Architect (SAMPLE role)")
        text = text.replace("by: Delivery lead, John Ranaudo", "by: Product Owner (SAMPLE role) and Architect (SAMPLE role)")
    if key == "08":
        text = text.replace("from Delivery lead, John Ranaudo", "from Tech Lead (SAMPLE role)")
        text = text.replace("from John Ranaudo", "from Tech Lead (SAMPLE role)")
    return text


def snapshot():
    s = chain.state()
    label, rows = chain.read_log()
    crit = chain.release_criteria()
    gates_ok = s.get("specify_gate") == "approved" and s.get("review_gate") == "approved"
    files = {}
    for k, p in VIEWABLE.items():
        with open(os.path.join(ROOT, p), encoding="utf-8") as f:
            files[k] = _display(f.read().replace("[APPROVER NAME]", chain.APPROVER).replace("[RELEASE APPROVER NAME]", chain.APPROVER), k)
    scopes = {}
    for a in ["ground", "discovery", "build", "test", "review", "release", "observe"]:
        try:
            scopes[a] = chain.gatekeeper.load_scope(a)
        except FileNotFoundError:
            scopes[a] = {"display_name": a, "may_read": [], "may_write": [], "may_not": []}
    scopes["specify"] = scopes["discovery"]
    scopes["verify"] = scopes["test"]
    build_v = "build-v1" if s["build"] in ("not run", "v1") else "build-v2"
    return {
        "label": chain.LABEL, "state": s, "audit_label": label, "audit": rows, "criteria": crit,
        "sign_enabled": gates_ok and all(c["met"] for c in crit) and s["release"] == "waiting",
        "title": chain.TITLE, "personas": {"product_owner": chain.PO, "architect": chain.ARCH, "tech_lead": chain.TECH, "delivery_lead": chain.JOHN},
        "orchestrator": dict(zip(["status", "next", "handed"], chain.orchestrator_status())),
        "files": files, "scopes": scopes, "approver": chain.APPROVER,
        "checks": {
            "specify": chain.specify_checks(),
            "build": chain.build_checks(build_v, s.get("denied_reviewed")) if s["build"] != "not run" else [],
            "verify": chain.verify_checks(),
        },
        "send_back_note": "",
        "slack": trails.slack_messages(),
        "github": trails.build_trails()[1],
    }


ACTIONS = {
    "reset": lambda b: chain.reset(),
    "specify": lambda b: chain.run_specify(),
    "specify-gate": lambda b: chain.specify_gate(b.get("decision", "reject")),
    "spec-gate": lambda b: chain.specify_gate(b.get("decision", "reject")),
    "build": lambda b: chain.run_build(),
    "verify": lambda b: chain.run_verify(),
    "review": lambda b: chain.run_review(),
    "review-gate": lambda b: chain.review_gate(b.get("decision", "judge")),
    "release": lambda b: chain.release(b.get("decision", "approve")),
    "orchestrator-approve": lambda b: (_ for _ in ()).throw(chain.StepError(chain.orchestrator_try_approve()["blocked"])),
}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "app", "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html")
        if u.path == "/slack":
            trails.write_files()
            return self._send(200, render_slack.render_page(trails.slack_messages()), "text/html")
        if u.path == "/api/state":
            trails.write_files()
            return self._send(200, json.dumps(snapshot()))
        return self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        u = urlparse(self.path)
        if not u.path.startswith("/api/"):
            return self._send(404, json.dumps({"error": "not found"}))
        action = u.path[5:]
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if action not in ACTIONS:
            return self._send(404, json.dumps({"error": "unknown action"}))
        try:
            ACTIONS[action](body)
            return self._send(200, json.dumps(snapshot()))
        except (chain.StepError, chain.AccessDenied) as e:
            snap = snapshot()
            snap["blocked"] = str(e)
            return self._send(409, json.dumps(snap))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8770)
    a = ap.parse_args()
    # Always start from the current scripted run, so the dashboard cannot serve a stale saved run.
    chain.reset()
    import subprocess
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "chain.py"), "auto"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"Pilot 1 demo: http://127.0.0.1:{a.port}/  (local only; Ctrl+C to stop)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
