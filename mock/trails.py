"""SAMPLE DATA. Illustrative scenario, not a real client.

Two audit trails derived from the demo's append-only event log:
  1. Slack: the three human gates (Spec, Review, Production).
  2. GitHub: pull requests, checks and reviews.

Grok Bot routes work and never approves.
"""
import json
import os

from mock import chain

ROOT = chain.ROOT
RUNS = chain.RUNS
JSONL = os.path.join(RUNS, "audit-trail.jsonl")
MD = os.path.join(RUNS, "audit-trail.md")
LABEL = chain.LABEL
REPO = "dv-demo-cloudcrest-agent-chain"
CHANNEL = "#delivery-approvals"

MAP = {
    ("Specify", "Write draft spec"): {
        "github": ("pull_request", 1, "spec PR: draft spec, checks: 3 failed", "checks failed")},
    ("Spec gate", "Reject draft spec"): {
        "slack": ("spec-gate", "Product Owner (SAMPLE role)", "Spec gate: REJECT draft spec. Product Owner (SAMPLE role)."),
        "github": ("review", 1, "Review comment mirrored from Slack: draft spec rejected by the Product Owner (SAMPLE role)", "changes_requested")},
    ("Spec gate", "Approve corrected spec"): None,
    ("Spec gate", "Merge spec PR"): {
        "github": ("merge", 1, "Spec PR merged after both Product Owner and Architect approvals on the same commit. Grok Bot routes; it does not approve.", "merged")},
    ("Build", "Read restricted file"): {
        "github": ("check", 2, "scope check: build agent DENIED read of restricted/ logged", "failed")},
    ("Build", "Write build"): None,
    ("Verify", "Run tests"): None,
    ("Review", "Write review report"): {
        "github": ("review", 2, "Review agent report: R1 credit auto-approval; R2 sales can read Requested Credit Limit; R3 denied restricted-file access; R4 minor naming note", "commented")},
    ("Review gate", "Reject build v1"): {
        "slack": ("review-gate", "Tech Lead (SAMPLE role)", "Review gate: REJECT build v1 on R1, R2 and R3. R4 dismissed with a reason. Tech Lead (SAMPLE role)."),
        "github": ("review", 2, "Review comment mirrored from Slack: build v1 rejected by the Tech Lead (SAMPLE role)", "changes_requested")},
    ("Review", "Recheck findings"): {
        "github": ("check", 2, "Review recheck: R1, R2 and R3 resolved on build v2", "passed")},
    ("Review gate", "Approve review"): {
        "slack": ("review-gate", "Tech Lead (SAMPLE role)", "Review gate: APPROVE. Tech Lead (SAMPLE role)."),
        "github": ("review", 2, "Review gate approved by the Tech Lead (SAMPLE role), mirrored from Slack", "approved")},
    ("Production gate", "Approve release"): {
        "slack": ("production-gate", "John Ranaudo (Delivery Lead)", "Production gate: APPROVE. John Ranaudo (Delivery Lead). Production approval: simulated. Demo org: Salesforce Developer Edition only."),
        "github": ("review", 2, "Production approval mirrored from Slack", "approved")},
    ("Production gate", "Merge release PR"): {
        "github": ("merge", 2, "Release PR merged by a person after John's Slack approval", "merged")},
    ("Production gate", "Write release record"): {
        "github": ("release_record", 2, "Release record links John's Slack approval, the merged PR and merge commit, and passing checks", "released")},
    ("Orchestrator", "Attempt approval"): {
        "github": ("check", 2, "Orchestrator approval attempt blocked and logged DENIED", "blocked")},
}


def _for(row):
    key = (row["stage"], row["action"])
    if key == ("Spec gate", "Approve corrected spec"):
        who = row["actor"]
        return {"slack": ("spec-gate", who, f"Spec gate: APPROVE corrected spec. {who}."),
                "github": ("review", 1, f"Approval mirrored from Slack: corrected spec approved by {who}", "approved")}
    if key == ("Build", "Write build"):
        if row["output_artifact"] == "build-v1":
            return {"github": ("pull_request", 2, "release PR: build v1, checks failed: auto-approval under $5,000; denied restricted-file access", "checks failed")}
        return {"github": ("commit", 2, "build v2: auto-approval removed; sales access to Requested Credit Limit removed; denied access explained", "committed")}
    if key == ("Verify", "Run tests"):
        if "v2" in row.get("input_artifact", ""):
            return {"github": ("check", 2, "Verify rerun: T1-T11 linked to the build v2 commit: passed", "passed")}
        return {"github": ("check", 2, "Verify: build v1, 9 of 10 pass, T8 failed", "failed")}
    return MAP.get(key)


def _slack_entry(eid, ts, tpl, actor, summary, stage):
    return {"trail": "slack", "source_event": eid, "sample_timestamp": ts, "stage": stage,
            "orchestrator": "Grok Bot (orchestrator): routes work, never approves",
            "channel": CHANNEL, "actor": actor, "template": f"slack/templates/{tpl}.json",
            "summary": summary, "approver_name": actor}


def _gh_entry(eid, ts, kind, pr, summary, status, stage):
    return {"trail": "github", "source_event": eid, "sample_timestamp": ts, "stage": stage,
            "orchestrator": "Grok Bot (orchestrator): routes work, never approves",
            "repo": REPO, "kind": kind, "pull_request": f"#{pr}", "summary": summary, "status": status}


def build_trails():
    _, rows = chain.read_log()
    slack, github = [], []
    for r in rows:
        m = _for(r)
        if not m:
            continue
        if "slack" in m:
            slack.append(_slack_entry(r["event_id"], r["sample_timestamp"], *m["slack"], r["stage"]))
        if "github" in m:
            github.append(_gh_entry(r["event_id"], r["sample_timestamp"], *m["github"], r["stage"]))
    return slack, github


def write_files():
    os.makedirs(RUNS, exist_ok=True)
    _, rows = chain.read_log()
    slack, github = build_trails()
    with open(JSONL, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"trail": "demo", **r}, ensure_ascii=False) + "\n")
        for e in sorted(slack + github, key=lambda e: (e["sample_timestamp"], e["trail"])):
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    lines = [f"# {LABEL}", "", "# " + chain.TITLE, "", "# Audit trail (readable view)", "",
             "Orchestrator: Grok Bot routes work and never approves.", "",
             "## Demo event log", "",
             "| ID | Sample time | Stage | Orchestrator | Actor | Action | Scope | Quality check | Approver | Decision | Tool | GitHub PR and commit | Slack thread |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| " + " | ".join([
            r["event_id"], r["sample_timestamp"], r["stage"], r.get("orchestrator", ""), r["actor"], r["action"],
            r["scope_result"], r["quality_check_result"], r.get("approver_name", ""), r["decision"], r.get("tool", ""),
            r.get("github_pr_and_commit", ""), r.get("slack_thread", "")]) + " |")
    lines += ["", f"## Trail 1: Slack approvals ({CHANNEL})", "", "| Source | Sample time | Actor | Message |", "|---|---|---|---|"]
    for e in slack:
        lines.append(f"| {e['source_event']} | {e['sample_timestamp']} | {e['actor']} | {e['summary']} |")
    lines += ["", f"## Trail 2: GitHub pull requests, reviews and checks ({REPO})", "", "| Source | Sample time | PR | Kind | Summary | Status |", "|---|---|---|---|---|---|"]
    for e in github:
        lines.append(f"| {e['source_event']} | {e['sample_timestamp']} | {e['pull_request']} | {e['kind']} | {e['summary']} | {e['status']} |")
    with open(MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def render_slack(entry):
    path = os.path.join(ROOT, entry["template"])
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    raw = raw.replace("{{summary}}", entry["summary"]).replace("{{sample_timestamp}}", entry["sample_timestamp"])
    raw = raw.replace("{{source_event}}", entry["source_event"]).replace("{{approver}}", entry.get("approver_name", ""))
    return json.loads(raw)


def slack_messages():
    slack, _ = build_trails()
    out = []
    for e in slack:
        try:
            payload = render_slack(e)
        except FileNotFoundError:
            payload = None
        out.append({**e, "payload": payload})
    return out
