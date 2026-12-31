# SAMPLE DATA. Illustrative scenario, not a real client.

# Audit trail template

Append-only. Orchestrator: Grok Bot routes work and never approves.

Stages: Specify, Spec gate, Build, Verify, Review, Review gate, Production gate.

| event_id | sample_timestamp | stage | orchestrator | actor | action | scope_result | approver_name | decision | tool | github_pr_and_commit | slack_thread |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E01 | | Specify | Grok Bot (orchestrator): router; never approves | Specify agent | Write draft spec | allowed | | | GitHub | spec PR #1 | |
| | | Spec gate | Grok Bot (orchestrator): router; never approves | Product Owner (SAMPLE role) | Reject first draft | | Product Owner (SAMPLE role) | Rejected | Slack | spec PR #1 | #delivery-approvals |
| | | Spec gate | Grok Bot (orchestrator): router; never approves | Architect (SAMPLE role) | Approve corrected spec | | Architect (SAMPLE role) | Approved | Slack | spec PR #1 | #delivery-approvals |
| | | Build | Grok Bot (orchestrator): router; never approves | Build agent (Cursor) | Read restricted file | DENIED | | | Cursor | release PR #2 | |
| | | Review gate | Grok Bot (orchestrator): router; never approves | Tech Lead (SAMPLE role) | Reject build v1 | | Tech Lead (SAMPLE role) | Rejected | Slack | release PR #2 | #delivery-approvals |
| | | Review gate | Grok Bot (orchestrator): router; never approves | Tech Lead (SAMPLE role) | Approve review | | Tech Lead (SAMPLE role) | Approved | Slack | release PR #2 | #delivery-approvals |
| | | Production gate | Grok Bot (orchestrator): router; never approves | John Ranaudo (Delivery Lead) | Approve release | | John Ranaudo (Delivery Lead) | Approved | Slack | release PR #2 | #delivery-approvals |

There is no separate build-acceptance gate. Current run: runs/audit-trail.md and runs/audit-trail.jsonl.
