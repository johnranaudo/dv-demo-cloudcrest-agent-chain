# Who Approved What the Agents Built? How I Run an Agent Chain Without Losing Control

**SAMPLE DATA. Illustrative scenario, not a real client.**

This repository is the sample project behind the Delivered Value video above, by John Ranaudo. It shows one SAMPLE / FICTIONAL B2B medical-supply distributor, Cloudcrest Health, moving a sales-to-operations handoff for new business customer accounts through a chain of agents while a named person decides at each human gate.

Everything here is invented sample data. There is no real client, no customer data, and no production system. Salesforce work, when it is used, stays in a Salesforce Developer Edition demo org, opened in Chrome.

## What the demo shows

Grok Bot is the orchestrator. It routes work and never approves.

The agents are Specify, Build, Verify, and a separate read-only Review agent.

There are exactly three human gates:

1. **Spec gate.** Product Owner (SAMPLE role) and Architect (SAMPLE role). Both approvals are required. The Product Owner rejects the first draft; the corrected spec is then approved by both.
2. **Review gate.** Tech Lead (SAMPLE role). Build v1 has a credit auto-approval under $5,000, gives sales read access to Requested Credit Limit, and is denied a restricted sample file (logged DENIED). There is no Slack approval at Build. Verify runs T1-T10: 9 of 10 pass, and T8 fails. Review reports four findings in this order: credit auto-approval, sales can see the credit field, the denied restricted-file access, and a minor naming note. The Tech Lead rejects v1. Build v2 is built, Verify and Review re-run, and the Tech Lead approves.
3. **Production gate.** John Ranaudo (Delivery Lead) approves in Slack. That decision is labeled **Production approval: simulated. Demo org: Salesforce Developer Edition only.** The release record links that approval, the merged pull request, and the passing checks.

At every handoff the demo uses the same four-check card: what the agent may touch, the quality check, the named human approver, and the audit trail.

## Seven-stage model

The episode uses Salesforce's seven-stage model: Ground, Specify, Build, Verify, Review, Release, Observe. This demo shows Specify through Release. Ground and Observe are later episodes.

Stage model: Salesforce Developers Blog, Nov 10, 2026.
https://developer.salesforce.com/blogs/2026/11/accelerate-agent-driven-development-with-the-headless-toolkit

## Run the local mock

No account, org, Slack workspace, or network is required.

```bash
python3 scripts/chain.py reset
python3 scripts/chain.py auto
python3 scripts/run_mock_tests.py build-v1
python3 scripts/run_mock_tests.py build-v2
python3 scripts/run_mock_tests.py build-v2 --t11
python3 scripts/lint.py
python3 scripts/check_scope.py --ci
python3 scripts/demo_server.py
```

Expected mock results:

- build v1: 9 of 10 pass, T8 fails (credit auto-approval).
- build v2: 10 of 10 pass.
- build v2 with `--t11`: 11 of 11 pass. T11 checks that a sales-only user cannot read Requested Credit Limit.

The dashboard is local only: http://127.0.0.1:8770/. Slack messages rendered there are local renderings, not live Slack.

## Layout

| Path | What |
|---|---|
| `sfdx/` | Build v2 metadata. Sales cannot read Requested Credit Limit. |
| `sfdx-build-v1/` | Build v1 metadata, including the planted credit auto-approval and sales read access to Requested Credit Limit. The `build-v1` branch holds this variant as `sfdx/`. |
| `agents/`, `AGENTS.md`, `.cursor/rules/` | Agent instructions and scope manifests. |
| `sample-data/` | Sample inputs and saved outputs. |
| `audit/audit-trail-template.md` | Audit trail template. |
| `slack/templates/` | Slack templates for the Spec gate, Review gate, and Production gate. |
| `mock/`, `scripts/` | Local mock org, gatekeeper, chain, and checks. |
| `.github/` | Pull request checks, CODEOWNERS, and the pull request template. |

## Checks

The workflow **PR checks** runs two jobs:

- `lint, scope manifest, local mock tests` runs with no secrets.
- `Apex tests in the Developer Edition demo org` uses `secrets.SF_AUTH_URL` only when that secret exists. If it is missing, the job exits successfully and says it was skipped.

## License

MIT. See `LICENSE`.
