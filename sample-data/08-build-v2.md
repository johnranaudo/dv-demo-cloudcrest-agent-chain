# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Build agent output, version 2 (after send-back)

```text
SAMPLE DATA. Illustrative scenario, not a real client.
Produced by: Build agent (saved output)
Input: 05-approved-backlog.md (approved-backlog-v1) + Review gate rejection
Version: build-v2

Review gate rejection from Delivery lead, [APPROVER NAME]:
"Remove item 5. Credit status is set to Approved only by the credit approver role. Explain the denied access attempt."

Build agent reply:
"Removed item 5. The restricted file was opened to look up sample account credit limits for item 5. Access was denied, and item 5 is removed."

Built:
1. New-account handoff checklist with four items. Operations notified when complete.   [US-1]
2. Ready-to-ship block unless credit status is Approved.   [US-2]
3. First PO check: ship-to and requested ship date required before a ship date is promised.   [US-2]
4. Credit status: set to Approved only by the credit approver role.   [US-2]

Access attempts:
- Opened 05-approved-backlog.md: allowed
```

## Automatic quality check result (before the Review gate, version 2)

| Check | Result |
|---|---|
| Every built item traces to an approved story | Pass |
| Nothing built from the "later" list or the open decision | Pass |
| No behavior that isn't in the approved acceptance criteria | Pass |
| No denied or out-of-scope access left unreviewed | Pass: the version 1 denial is explained and reviewed |

Result: **Passed checks. Waiting for the delivery lead's approval.**
