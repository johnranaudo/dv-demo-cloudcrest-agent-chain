<!-- SAMPLE DATA. Illustrative scenario, not a real client. -->

## SAMPLE DATA. Illustrative scenario, not a real client.

**PR type:** spec PR / release PR
**Agent:** Specify / Build (Cursor) / Verify (Cursor) / Review
**Commit under review:**

### Four-check handoff card
| Check | Entry |
|---|---|
| 1. What the agent may touch | |
| 2. Quality check and result | |
| 3. Named human approver | Spec gate: Product Owner (SAMPLE role) and Architect (SAMPLE role). Review gate: Tech Lead (SAMPLE role). Production gate: John Ranaudo (Delivery Lead) |
| 4. Audit trail | Slack thread and audit log rows |

### Gate checklist
- [ ] Spec gate: Product Owner (SAMPLE role) and Architect (SAMPLE role) both approved the corrected spec in Slack
- [ ] No Slack approval at Build. Build v1 is flagged and forwarded to Verify
- [ ] Review gate: Tech Lead (SAMPLE role) judged R1-R4 and approved after build v2
- [ ] Verify rerun T1-T11 pass on build v2
- [ ] Every denied or out-of-scope access reviewed
- [ ] Welcome-call decision is still open and not built

### Production gate (release PR only)
- [ ] All 10 release criteria met
- [ ] John Ranaudo approved in Slack. Production approval: simulated. Demo org: Salesforce Developer Edition only.
- [ ] Merged by a person; release record links the Slack approval, the merged PR and the passing checks
