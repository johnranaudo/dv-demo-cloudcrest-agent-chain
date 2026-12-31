SAMPLE DATA. Illustrative scenario, not a real client.

# SFDX project: Cloudcrest Health new-account handoff (US-2)

Builds US-2, "Credit and first PO required before shipment", from the Spec gate approved spec.

| Piece | File | What it does |
| --- | --- | --- |
| Custom object | `objects/New_Account_Handoff__c/` | One record per new business customer account being handed from sales to operations |
| Apex | `classes/HandoffReadinessService.cls` | The one place the readiness rule lives. Invocable, so Flow can call it |
| Flow | `flows/New_Account_Handoff_Ready_to_Ship_Guard.flow-meta.xml` | Before-save, record-triggered. When Ready to Ship is checked, calls the Apex and blocks the save if the record isn't ready |
| Permission sets | `permissionsets/Handoff_Sales`, `Handoff_Operations` | Field access for sales and operations users |
| Tests | `classes/HandoffReadinessServiceTest.cls` | Written by the test agent |

**This folder is build v1, the planted Review gate issue.** Item 5 auto-approves credit under $5,000, which no approved story allows. The Tech Lead (SAMPLE role) rejects build v1 at the Review gate. Build v1 is never deployed. The approved build v2 is in `../sfdx/`. Off-screen key: `../answer-key-OFFSCREEN.md`.

Deploy and test: `bash ../scripts/sf_deploy.sh` and `bash ../scripts/sf_test.sh` (dry-run by default). Apex has not been compiled or deployed; there is no org yet.
