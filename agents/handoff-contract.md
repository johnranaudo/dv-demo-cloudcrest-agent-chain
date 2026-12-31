SAMPLE DATA — fictional company, for demonstration only.

# Handoff contract

Every handoff between agents, and every gate, shows four things. The demo shows them on screen at each step, and each one is recorded in the audit trail.

| Item | Question it answers | Where it lives |
| --- | --- | --- |
| **Allowed scope** | What may this agent touch? | `agents/scopes/<agent>.scope.json` (paths, orgs, actions) |
| **Quality check** | What must its output pass before the next step? | The agent's config, `quality_checks` |
| **Approver** | Which named human decides? | The gate record, `approved_by` |
| **Audit entry** | What was done, checked and decided, by whom, when? | `audit/audit-trail.jsonl` and `audit/audit-trail.md` |

## Handoff note template (each agent ends its run with this)

```text
SAMPLE DATA — fictional company, for demonstration only.
HANDOFF NOTE
From: <agent>
To: <next agent or gate>
Inputs received: <files, with the approval that released them>
Outputs produced: <files>
Scope used: <manifest id>; anything outside it: none | <explain>
Quality checks run: <check>: <pass/fail>
Open questions for a human: <list or none>
Approval status: NOT APPROVED — awaiting <named approver>
```
