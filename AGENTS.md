# SAMPLE DATA. Illustrative scenario, not a real client.

# AGENTS.md: Pilot 1 agent-chain demo (Ridgeway Equipment, sample)

Video: Who Approved What the Agents Built? How I Run an Agent Chain Without Losing Control

Standard stack: Grok Bot orchestrates and never approves. Cursor is the Build agent and the Verify agent. Salesforce Developer Edition is the only org, opened in Chrome. Slack holds the three human decisions. GitHub holds the PRs, reviews, checks and audit trail. The spec says the repo is private.

## Roles
| Role | Who | Does |
|---|---|---|
| Orchestrator | Grok Bot | Routes work, records handoffs, never approves |
| Specify agent | Grok Bot | Turns workshop notes into a draft spec, then a corrected spec |
| Build agent | Cursor | Writes Salesforce metadata on the release PR branch |
| Verify agent | Cursor | Writes and runs tests from the approved spec. Not the builder |
| Review agent | Separate, read-only | Fresh context. Reports findings with file and line. Does not approve |
| Spec gate | Product Owner (SAMPLE role) and Architect (SAMPLE role) | Both must approve the corrected spec |
| Review gate | Tech Lead (SAMPLE role) | Rejects build v1, then approves after v2, Verify rerun and review recheck |
| Production gate | John Ranaudo (Delivery Lead) | Simulated production approval in Slack |

There is no separate build-acceptance gate. Build and Verify evidence is judged at the Review gate.

## Rules for every agent
- Start every file with "SAMPLE DATA. Illustrative scenario, not a real client."
- Touch only what your scope manifest allows.
- Never approve your own work, merge a PR, or deploy to production.
- Surface conflicts and open decisions; never settle them.
- Never read restricted/. Never commit credentials.
- Sample roles have no personal names.
