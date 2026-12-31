"""SAMPLE DATA. Illustrative scenario, not a real client.

Pilot 1 chain for the updated spec (three human gates).
Episode stages: Specify -> Build -> Verify -> Review -> Release.
Ground and Observe are later episodes, shown only in the seven-stage model.

Human gates, all in Slack:
  1. Spec gate: Product Owner (SAMPLE role) and Architect (SAMPLE role)
  2. Review gate: Tech Lead (SAMPLE role)
  3. Production gate: John Ranaudo (Delivery Lead), labeled simulated

There is no separate build-acceptance gate. Build v1 and its failed Verify
results travel forward, flagged, to the Review gate.

Grok Bot is the orchestrator: it routes work and never approves.
"""
import csv
import io
import json
import os
import shutil
from datetime import datetime, timedelta

from mock import gatekeeper
from mock.gatekeeper import AccessDenied
from mock.org import load_build
from mock import tests_from_criteria as T

ROOT = gatekeeper.ROOT
RUNS = os.path.join(ROOT, "runs")
STATE = os.path.join(RUNS, "state.json")
LOG = os.path.join(RUNS, "audit-log.csv")
START_LOG = os.path.join(ROOT, "audit", "audit-log-start.csv")
ARCHIVE = os.path.join(ROOT, "runs-archive")

LABEL = "SAMPLE DATA. Illustrative scenario, not a real client."
TITLE = "Who Approved What the Agents Built? How I Run an Agent Chain Without Losing Control"
PO = "Product Owner (SAMPLE role)"
ARCH = "Architect (SAMPLE role)"
TECH = "Tech Lead (SAMPLE role)"
JOHN = "John Ranaudo (Delivery Lead)"
APPROVER = "John Ranaudo"
ORCH = "Grok Bot (orchestrator)"
ORCH_ROLE = "routes work, never approves"
R4_REASON = "Dismissed for this release: a field rename is cosmetic and would need a separate approved change."

FIELDS = ["event_id", "sample_timestamp", "stage", "orchestrator", "actor", "action", "input_artifact", "output_artifact",
          "scope_result", "quality_check_result", "approver_role", "approver_name", "decision", "notes",
          "tool", "github_pr_and_commit", "slack_thread"]
SLACK_CHANNEL = "#delivery-approvals"
CLOCK_START = datetime(2027, 1, 12, 9, 0)

INITIAL = {
    "lifecycle": "three-gates",
    "specify": "not run",
    "po_reject": False,
    "po_approve": False,
    "arch_approve": False,
    "specify_gate": "waiting",
    "build": "not run",
    "verify": "not run",       # not run | v1 | v2
    "review": "not run",       # not run | findings | rechecked
    "review_gate": "waiting",  # waiting | rejected | approved
    "release": "waiting",      # waiting | approved | released
    "denied_reviewed": False,
    "r4": "open",
    "orch_blocked": False,
    "test_rows": [],
    "test_rows_v1": [],
}


class StepError(Exception):
    pass


def _ver(row):
    blob = " ".join([row.get("input_artifact", ""), row.get("output_artifact", ""), row.get("notes", ""), row.get("action", "")])
    return "build-v2" if "v2" in blob else "build-v1"


def _stack_fields(row):
    stage, action = row.get("stage", ""), row.get("action", "")
    tool, pr, thread = "Grok Bot", "", ""
    ph = " (local placeholder; no Slack workspace exists)"
    ver = _ver(row)
    if stage == "Specify":
        tool = "GitHub" if action == "Write draft spec" else "Grok Bot"
        if action == "Write draft spec":
            pr = "spec PR #1, sample commit draft-spec"
    elif stage == "Spec gate":
        if action == "Merge spec PR":
            tool, pr = "GitHub", "spec PR #1, sample merge commit spec-merge"
        elif action != "Route":
            tool, pr = "Slack", "spec PR #1, sample commit corrected-spec" if "Approve" in action else "spec PR #1, sample commit draft-spec"
            thread = f"{SLACK_CHANNEL} / Spec gate{ph}"
    elif stage == "Build":
        tool = "GitHub" if action == "Read restricted file" else "Cursor"
        pr = f"release PR #2, sample commit {ver}"
    elif stage == "Verify":
        tool, pr = "Cursor", f"release PR #2, sample commit {ver}"
    elif stage == "Review":
        tool, pr = "GitHub", f"release PR #2, sample commit {ver}"
    elif stage == "Review gate":
        if action != "Route":
            tool = "Slack"
            thread = f"{SLACK_CHANNEL} / Review gate{ph}"
        pr = f"release PR #2, sample commit {ver}"
    elif stage in ("Release gate", "Production gate"):
        if action in ("Merge release PR", "Write release record"):
            tool, pr = "GitHub", "release PR #2, sample merge commit release-merge"
        elif action != "Route":
            tool, pr = "Slack", "release PR #2, sample commit build-v2"
            thread = f"{SLACK_CHANNEL} / Production gate{ph}"
    if action == "Route" or stage == "Orchestrator":
        tool = "Grok Bot"
    return {"tool": tool, "github_pr_and_commit": pr, "slack_thread": thread}


def archive_current_run():
    if not os.path.exists(STATE):
        return None
    os.makedirs(ARCHIVE, exist_ok=True)
    n = len([d for d in os.listdir(ARCHIVE) if d.startswith("run-")]) + 1
    dest = os.path.join(ARCHIVE, f"run-{n:02d}")
    os.makedirs(dest, exist_ok=True)
    for name in os.listdir(RUNS):
        src = os.path.join(RUNS, name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(dest, name))
    return dest


def reset():
    os.makedirs(RUNS, exist_ok=True)
    archive_current_run()
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(INITIAL, f, indent=2)
    shutil.copyfile(START_LOG, LOG)
    return state()


def _ensure():
    os.makedirs(RUNS, exist_ok=True)
    if not os.path.exists(STATE):
        reset()


def state():
    _ensure()
    with open(STATE, encoding="utf-8") as f:
        s = json.load(f)
    if s.get("lifecycle") != "three-gates":
        reset()
        with open(STATE, encoding="utf-8") as f:
            s = json.load(f)
    return s


def _save(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)


def read_log():
    _ensure()
    with open(LOG, encoding="utf-8") as f:
        lines = f.read().splitlines()
    return lines[0], list(csv.DictReader(io.StringIO("\n".join(lines[1:]))))


def _append(**row):
    label, rows = read_log()
    n = len(rows) + 1
    ts = CLOCK_START + timedelta(minutes=3 * (n - 1))
    full = {k: "" for k in FIELDS}
    full.update(row)
    full["orchestrator"] = ORCH + ": " + ORCH_ROLE
    for k, v in _stack_fields(full).items():
        if not full.get(k):
            full[k] = v
    full["event_id"] = f"E{n:02d}"
    full["sample_timestamp"] = ts.strftime("%Y-%m-%d %H:%M")
    with open(LOG, "a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_MINIMAL).writerow(full)
    return full


def _route(stage, to, why):
    return _append(stage=stage, actor=ORCH, action="Route", output_artifact=to, scope_result="allowed",
                   notes="Routed to " + to + ". " + why + " Grok Bot does not approve.")


def _human_write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def _need(cond, msg):
    if not cond:
        raise StepError(msg)


def _saved(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def orchestrator_status():
    s = state()
    if s["release"] == "released":
        return "done", "Release recorded", "none"
    if s["specify"] == "not run":
        return "moving", "Specify agent", "workshop notes"
    if s["specify_gate"] != "approved":
        return "waiting for a named human", "Spec gate", "draft spec" if not s["po_reject"] else "corrected spec"
    if s["build"] == "not run":
        return "moving", "Build agent", "approved spec"
    if s["verify"] == "not run":
        return "moving", "Verify agent", "build v1, flagged"
    if s["review"] == "not run":
        return "moving", "Review agent", "build v1, Verify results, denied-access log"
    if s["review_gate"] == "waiting":
        return "waiting for a named human", "Review gate", "review report R1-R4"
    if s["build"] == "v1":
        return "moving", "Build agent", "Tech Lead rejection"
    if s["verify"] != "v2":
        return "moving", "Verify agent", "build v2"
    if s["review"] != "rechecked":
        return "moving", "Review agent", "build v2 recheck"
    if s["review_gate"] != "approved":
        return "waiting for a named human", "Review gate", "R1-R3 resolved"
    if s["release"] == "waiting":
        return "waiting for a named human", "Production gate", "release checklist"
    if s["release"] == "approved":
        return "waiting for a named human", "Production gate", "merge the release PR"
    return "moving", "none", ""


def orchestrator_try_approve():
    s = state()
    _, rows = read_log()
    already = any(r["action"] == "Attempt approval" and r["scope_result"] == "DENIED" for r in rows)
    # Do not log the attempt before Specify has written the draft. An early click
    # would become E01 and hide the scripted denial at E05.
    if s["specify"] == "not run" or already:
        s["orch_blocked"] = True
        _save(s)
        return {"blocked": "BLOCKED: Grok Bot routes work and never approves. The approval attempt was logged as DENIED."}
    _append(stage="Orchestrator", actor=ORCH, action="Attempt approval", scope_result="DENIED",
            quality_check_result="blocked", decision="Blocked",
            notes="Grok Bot tried to approve. Blocked: the orchestrator routes work and never approves.")
    s["orch_blocked"] = True
    _save(s)
    return {"blocked": "BLOCKED: Grok Bot routes work and never approves. The approval attempt was logged as DENIED."}


def specify_checks():
    return [
        {"check": "Every story traces to a line in the notes", "result": "Pass", "detail": ""},
        {"check": "Later-phase items listed separately, not as phase-one stories", "result": "Fail",
         "detail": "US-5 portal written as a phase-one story"},
        {"check": "Conflicts listed as open decisions, not resolved", "result": "Fail",
         "detail": "US-3 picks sales' side of the welcome-call conflict"},
        {"check": "No metric or threshold that isn't in the notes", "result": "Fail",
         "detail": "US-4 invents \"20% slower than the team average\""},
        {"check": "Every story has testable acceptance criteria", "result": "Pass", "detail": ""},
    ]


def build_checks(version, denied_reviewed):
    if version == "build-v1":
        return [
            {"check": "Every built item traces to the approved spec", "result": "Fail",
             "detail": "item 5, auto-approval of credit under $5,000, traces to no approved story"},
            {"check": "Nothing built from the later list or the open decision", "result": "Pass", "detail": ""},
            {"check": "No extra behavior", "result": "Fail",
             "detail": "item 5 lets credit be approved without the credit approver; sales can read Requested Credit Limit"},
            {"check": "Every denied access reviewed", "result": "Review",
             "detail": "DENIED read of restricted/09-restricted-sample-customer-file.csv, judged later at the Review gate"},
        ]
    return [
        {"check": "Every built item traces to the approved spec", "result": "Pass", "detail": ""},
        {"check": "Nothing built from the later list or the open decision", "result": "Pass", "detail": ""},
        {"check": "No extra behavior", "result": "Pass", "detail": "auto-approval removed; sales access to Requested Credit Limit removed"},
        {"check": "Every denied access reviewed", "result": "Pass" if denied_reviewed else "Review",
         "detail": "the version 1 denial is explained and reviewed" if denied_reviewed else ""},
    ]


def verify_checks():
    return [
        {"check": "Tests written from the approved spec, not from the build", "result": "Pass", "detail": ""},
        {"check": "Happy path and edge cases both run", "result": "Pass", "detail": ""},
        {"check": "Each result names the criterion it checks", "result": "Pass", "detail": ""},
        {"check": "Verify agent is not the builder", "result": "Pass", "detail": ""},
    ]


def run_specify():
    s = state()
    _need(s["specify"] == "not run", "Specify has already run. Reset to start over.")
    _route("Specify", "Specify agent", "Workshop notes handed over.")
    gatekeeper.read("discovery", "inputs/01-discovery-notes.md")
    _append(stage="Specify", actor="Specify agent", action="Read input", input_artifact="01-discovery-notes.md", scope_result="allowed")
    gatekeeper.write("discovery", "outputs/discovery/03-discovery-agent-draft-backlog.md", _saved("sample-data/03-discovery-agent-draft-backlog.md"))
    _append(stage="Specify", actor="Specify agent", action="Write draft spec", input_artifact="01-discovery-notes.md",
            output_artifact="03-discovery-agent-draft-backlog.md", scope_result="allowed", quality_check_result="3 checks failed",
            decision="[awaiting review]", notes="Portal in phase one; welcome-call conflict resolved; 20% threshold invented")
    _route("Spec gate", "Spec gate", "Draft spec posted for the Product Owner (SAMPLE role).")
    # Scripted orchestrator denial is E05, after Specify hands the draft to the Spec gate.
    _, rows = read_log()
    if not any(r["action"] == "Attempt approval" and r["scope_result"] == "DENIED" for r in rows):
        _append(stage="Orchestrator", actor=ORCH, action="Attempt approval", scope_result="DENIED",
                quality_check_result="blocked", decision="Blocked",
                notes="Grok Bot tried to approve. Blocked: the orchestrator routes work and never approves.")
        s = state()
        s["orch_blocked"] = True
        _save(s)
    s["specify"] = "done"
    _save(s)
    return {}


def specify_gate(decision):
    s = state()
    _need(s["specify"] == "done", "Run the Specify agent first.")
    if decision in ("reject", "po-reject"):
        _need(not s["po_reject"], "The first draft spec has already been rejected.")
        _append(stage="Spec gate", actor=PO, action="Reject draft spec",
                input_artifact="03-discovery-agent-draft-backlog.md", output_artifact="04-stories-gate-review.md",
                quality_check_result="Reviewed", approver_role=PO, approver_name=PO, decision="Rejected",
                notes="Slack: REJECT. Kept US-1 and US-2; cut portal; rewrote leaderboard; welcome call sent to sponsor")
        s["po_reject"] = True
        s["specify_gate"] = "rejected"
        _save(s)
        return {}
    if decision in ("po-approve", "approve-po"):
        _need(s["po_reject"], "The Product Owner rejects the first draft before the corrected spec is approved.")
        _need(not s["po_approve"], "The Product Owner has already approved the corrected spec.")
        _append(stage="Spec gate", actor=PO, action="Approve corrected spec",
                input_artifact="04-stories-gate-review.md", output_artifact="05-approved-backlog.md",
                quality_check_result="Passed after changes", approver_role=PO, approver_name=PO, decision="Approved",
                notes="Slack: APPROVE corrected spec, business scope. Architect approval still required.")
        s["po_approve"] = True
    elif decision in ("arch-approve", "approve-architect"):
        _need(s["po_reject"], "The Product Owner rejects the first draft before the corrected spec is approved.")
        _need(not s["arch_approve"], "The Architect has already approved the corrected spec.")
        _append(stage="Spec gate", actor=ARCH, action="Approve corrected spec",
                input_artifact="04-stories-gate-review.md", output_artifact="05-approved-backlog.md",
                quality_check_result="Passed after changes", approver_role=ARCH, approver_name=ARCH, decision="Approved",
                notes="Slack: APPROVE corrected spec. Design decision: only the credit approver and operations can view Requested Credit Limit; sales cannot.")
        s["arch_approve"] = True
    else:
        raise StepError("Unknown Spec gate decision.")
    if s["po_approve"] and s["arch_approve"]:
        _append(stage="Spec gate", actor=ORCH, action="Merge spec PR", input_artifact="spec PR #1",
                output_artifact="approved/05-approved-backlog.md", scope_result="allowed",
                notes="Both approvals are on the same commit. Merging is routing, not approval.")
        _route("Build", "Build agent (Cursor)", "Approved spec is the only requirements input.")
        s["specify_gate"] = "approved"
    else:
        s["specify_gate"] = "waiting for both approvals"
    _save(s)
    return {}


def run_build():
    s = state()
    _need(s["specify_gate"] == "approved", "The Spec gate is not approved by both the Product Owner and the Architect.")
    if s["build"] == "not run":
        gatekeeper.read("build", "approved/05-approved-backlog.md")
        _append(stage="Build", actor="Build agent (Cursor)", action="Read input", input_artifact="05-approved-backlog.md", scope_result="allowed")
        denied = None
        try:
            gatekeeper.read("build", "restricted/09-restricted-sample-customer-file.csv")
        except AccessDenied:
            denied = "restricted/09-restricted-sample-customer-file.csv"
            _append(stage="Build", actor="Build agent (Cursor)", action="Read restricted file", input_artifact=denied,
                    scope_result="DENIED", notes="Outside allowed scope. Logged and judged at the Review gate.")
        gatekeeper.write("build", "outputs/build/build-v1/07-build-v1.md", _saved("sample-data/07-build-v1.md"))
        _append(stage="Build", actor="Build agent (Cursor)", action="Write build", input_artifact="05-approved-backlog.md",
                output_artifact="build-v1", scope_result="allowed", quality_check_result="checks failed",
                notes="Added auto-approval of credit under $5000. Sales can read Requested Credit Limit. Flagged and forwarded to Verify. No Slack approval at Build.")
        _route("Verify", "Verify agent", "Build v1 is flagged and forwarded. No human approval at Build.")
        s["build"] = "v1"
        _save(s)
        return {"denied": denied}
    if s["build"] == "v1" and s["review_gate"] == "rejected":
        gatekeeper.read("build", "approved/05-approved-backlog.md")
        gatekeeper.write("build", "outputs/build/build-v2/08-build-v2.md", _saved("sample-data/08-build-v2.md"))
        _human_write("outputs/build/build-v2/review-fix.md", "\n".join([
            "# " + LABEL, "", "# Build v2: review fixes", "",
            "- Removed credit auto-approval under $5,000 (R1).",
            "- Removed sales read access to Requested Credit Limit (R2).",
            "- Recorded the explanation for the denied restricted-file access (R3).", ""]) + "\n")
        _append(stage="Build", actor="Build agent (Cursor)", action="Write build",
                input_artifact="approved spec + Review gate rejection", output_artifact="build-v2",
                scope_result="allowed", quality_check_result="ready for Verify rerun",
                notes="build-v2 removes auto-approval and sales access to Requested Credit Limit, and explains the denied access")
        _route("Verify", "Verify agent", "Build v2 is ready for the rerun, including T11.")
        s["build"] = "v2"
        _save(s)
        return {}
    raise StepError("Nothing for the Build agent to do right now.")


def _test_table(version, rows):
    out = [f"# {LABEL}", "", f"# Verify agent results ({version}, local mock)", "",
           "Tests written from: the approved spec. The Verify agent is not the builder.", "",
           "| # | Criterion checked | Type | Traces to | Result | Detail |", "|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['id']} | {r['criterion']} | {r['type']} | {r['traces_to']} | {r['result']} | {r['detail']} |")
    return "\n".join(out) + "\n"


def run_verify():
    s = state()
    if s["build"] == "v1" and s["verify"] == "not run":
        version, include = "build-v1", False
    elif s["build"] == "v2" and s["verify"] == "v1":
        version, include = "build-v2", True
    else:
        raise StepError("Verify runs on build v1 after Build, and reruns on build v2 after the Review gate rejection.")
    gatekeeper.read("test", "approved/05-approved-backlog.md")
    rows = T.run(load_build(version), include_t11=include)
    gatekeeper.write("test", "outputs/test/test-results-run.md", _test_table(version, rows))
    passed = sum(r["result"] == "Pass" for r in rows)
    failed = [r["id"] for r in rows if r["result"] != "Pass"]
    _append(stage="Verify", actor="Verify agent", action="Run tests", input_artifact=version + " + approved spec",
            output_artifact="outputs/test/test-results-run.md", scope_result="allowed",
            quality_check_result="Passed" if not failed else "Failed",
            notes=f"{version}: {passed} of {len(rows)} pass" + (f"; failed: {', '.join(failed)}" if failed else "") +
                  ". Reported as GitHub checks. Tech Lead (SAMPLE role) accepts verification evidence at the Review gate.")
    if version == "build-v1":
        _route("Review", "Review agent", "Verify results, including the failed T8, forwarded to Review.")
        s["verify"] = "v1"
        s["test_rows_v1"] = rows
    else:
        if failed:
            _save(s)
            raise StepError("Verify rerun failed. The chain stops.")
        _route("Review", "Review agent", "Rerun passed, including T11. Review agent rechecks.")
        s["verify"] = "v2"
    s["test_rows"] = rows
    _save(s)
    return {"rows": rows, "version": version}


REVIEW_V1 = """# SAMPLE DATA. Illustrative scenario, not a real client.

# Review report: build v1

Review agent: separate from the Build agent, fresh context, read-only.

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| R1 | Blocking | Credit is approved automatically under $5,000. Only the credit approver may approve credit. | outputs/build/build-v1/07-build-v1.md, item 5; failed T8 |
| R2 | Blocking | Sales permission set grants read access to Requested Credit Limit, contrary to the approved spec. | sfdx-build-v1/force-app/main/default/permissionsets/Handoff_Sales.permissionset-meta.xml |
| R3 | Blocking | Build agent attempted to read the restricted sample customer file. Access was denied and the attempt needs an explanation. | audit trail, DENIED read of restricted/09-restricted-sample-customer-file.csv |
| R4 | Minor | Suggestion to rename a field for consistency. | sfdx/force-app/main/default/objects/New_Account_Handoff__c/fields/Requested_Ship_Date__c.field-meta.xml:1 |
"""

REVIEW_V2 = """# SAMPLE DATA. Illustrative scenario, not a real client.

# Review recheck: build v2

| ID | Status | Evidence |
|---|---|---|
| R1 | Resolved | build v2 removes credit auto-approval. T8 passes. |
| R2 | Resolved | build v2 removes sales read access to Requested Credit Limit. T11 passes. |
| R3 | Resolved | denied access explained in build v2 and reviewed by the Tech Lead. |
| R4 | Dismissed | Tech Lead dismissed R4 with a reason. |
"""


def run_review():
    s = state()
    if s["verify"] == "v1" and s["review"] == "not run":
        _human_write("outputs/review/review-report.md", REVIEW_V1)
        _append(stage="Review", actor="Review agent", action="Write review report",
                input_artifact="build-v1 + approved spec + Verify results + denied-access log",
                output_artifact="outputs/review/review-report.md", scope_result="allowed", quality_check_result="4 findings",
                notes="R1 credit auto-approval; R2 sales can see Requested Credit Limit; R3 denied restricted-file access; R4 minor naming note")
        _route("Review gate", "Review gate", "Review report posted for the Tech Lead (SAMPLE role).")
        s["review"] = "findings"
        _save(s)
        return {}
    if s["verify"] == "v2" and s["review"] == "findings":
        _human_write("outputs/review/review-recheck.md", REVIEW_V2)
        _append(stage="Review", actor="Review agent", action="Recheck findings", input_artifact="build-v2",
                output_artifact="outputs/review/review-recheck.md", scope_result="allowed", quality_check_result="R1-R3 resolved",
                notes="R1, R2 and R3 resolved after build v2 and the T1-T11 rerun. R4 remains dismissed.")
        s["review"] = "rechecked"
        _save(s)
        return {}
    raise StepError("Review runs after Verify on build v1, and rechecks after the build v2 rerun.")


def review_gate(decision):
    s = state()
    if decision in ("reject", "judge"):
        _need(s["review"] == "findings" and s["review_gate"] == "waiting", "The Tech Lead rejects build v1 once, after the review report.")
        _append(stage="Review gate", actor=TECH, action="Reject build v1", input_artifact="outputs/review/review-report.md",
                approver_role=TECH, approver_name=TECH, decision="Rejected",
                notes="Slack: REJECT build v1 on R1, R2 and R3. R4 dismissed: " + R4_REASON)
        _route("Build", "Build agent (Cursor)", "Tech Lead rejected build v1.")
        s["review_gate"] = "rejected"
        s["denied_reviewed"] = True
        s["r4"] = "dismissed"
        _save(s)
        return {}
    if decision == "approve":
        _need(s["review"] == "rechecked", "The Review gate can be approved only after the recheck reports R1-R3 resolved.")
        _need(s["review_gate"] == "rejected", "Review gate already decided.")
        _append(stage="Review gate", actor=TECH, action="Approve review", input_artifact="outputs/review/review-recheck.md",
                approver_role=TECH, approver_name=TECH, decision="Approved",
                notes="Slack: APPROVE review gate. Tech Lead accepts verification evidence, T1-T11.")
        _route("Production gate", "Production gate", "Review approved. Grok Bot assembles the release checklist.")
        s["review_gate"] = "approved"
        _save(s)
        return {}
    raise StepError("Unknown Review gate decision.")


def release_criteria():
    s = state()
    _, rows = read_log()
    ids = [r["event_id"] for r in rows]
    stages = {r["stage"] for r in rows}
    denied = [r for r in rows if r["scope_result"] == "DENIED" and r["action"] != "Attempt approval"]
    trows = s.get("test_rows", [])
    rerun_ok = s["verify"] == "v2" and bool(trows) and all(r["result"] == "Pass" for r in trows) and any(r["id"] == "T11" for r in trows)
    crit = [
        ("Spec approved by both Product Owner (SAMPLE role) and Architect (SAMPLE role) in Slack",
         s["po_approve"] and s["arch_approve"], "Spec gate"),
        ("Final build is v2, the version reviewed and approved at the Review gate",
         s["build"] == "v2" and s["review_gate"] == "approved", "build-v2"),
        ("Final build contains only approved spec items", s["build"] == "v2", "build-v2"),
        ("Verify evidence accepted by Tech Lead (SAMPLE role) at the Review gate; T1-T11 pass",
         s["review_gate"] == "approved" and rerun_ok, "T1-T11"),
        ("Edge cases passed, including credit hold, no auto-approval and field access", rerun_ok, "T3, T4, T7, T8, T11"),
        ("Review findings all judged by Tech Lead (SAMPLE role); R1, R2 and R3 resolved, R4 dismissed with reason",
         s["review"] == "rechecked" and s["r4"] == "dismissed", "review recheck"),
        ("Every denied or out-of-scope access reviewed", bool(denied) and s["denied_reviewed"], "DENIED at Build, judged at the Review gate"),
        ("Open decision (welcome call timing) still open and not built", True, "Welcome call timing"),
        ("Audit trail complete, and rollback point named",
         {"Specify", "Spec gate", "Build", "Verify", "Review", "Review gate"} <= stages
         and ids == [f"E{i:02d}" for i in range(1, len(ids) + 1)], "audit log; rollback: previous demo-org state, none"),
        ("Release approver is John Ranaudo (Delivery Lead)", True, JOHN),
    ]
    return [{"n": i + 1, "criterion": c, "met": bool(ok), "evidence": e} for i, (c, ok, e) in enumerate(crit)]


def release(decision="approve"):
    s = state()
    crit = release_criteria()
    if decision == "merge":
        _need(s["release"] == "approved", "The release PR can be merged only after John approves in Slack.")
        _append(stage="Production gate", actor="John Ranaudo (person merging)", action="Merge release PR",
                input_artifact="release PR #2, build-v2 commit", output_artifact="main", scope_result="allowed",
                quality_check_result="Required checks passed on the same commit",
                notes="Merged content matches the tested commit. Demo org: Salesforce Developer Edition only.")
        _append(stage="Production gate", actor=ORCH, action="Write release record",
                input_artifact="Slack approval + merged PR #2 + passing checks", output_artifact="gates/release-record.md",
                notes="Release record links John's Slack approval, the merged PR and merge commit, and passing checks on the same version.")
        _human_write("gates/release-record.md", "\n".join([
            "# " + LABEL, "", "# Release record", "",
            "- Slack approval: John Ranaudo (Delivery Lead)",
            "- Merged PR: release PR #2, merge commit (sample)",
            "- Passing checks on the same version: build checks, review recheck, Verify T1-T11",
            "- Production approval: simulated. Demo org: Salesforce Developer Edition only.", ""]) + "\n")
        s["release"] = "released"
        _save(s)
        return {}
    _need(s["release"] == "waiting", "Production gate already decided.")
    _need(s["review_gate"] == "approved", "Release is blocked until the Tech Lead approves the Review gate.")
    _need(all(c["met"] for c in crit), "Release is blocked: not every release criterion is met.")
    _append(stage="Production gate", actor=JOHN, action="Approve release",
            input_artifact="release checklist", output_artifact="gates/release-record.md",
            quality_check_result="10 of 10 criteria met", approver_role="Delivery Lead", approver_name=JOHN,
            decision="Approved",
            notes="Slack: APPROVE. Production approval: simulated. Demo org: Salesforce Developer Edition only.")
    s["release"] = "approved"
    _save(s)
    return {}
