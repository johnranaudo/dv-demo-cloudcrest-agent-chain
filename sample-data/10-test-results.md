# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Test agent results (against build-v2)

```text
SAMPLE DATA. Illustrative scenario, not a real client.
Produced by: Test agent (saved output)
Inputs: build-v2 and 05-approved-backlog.md (approved-backlog-v1)
Tests written from: the approved acceptance criteria

#   Criterion checked                                              Type        Result
T1  Checklist has the four items; ops notified when complete       Happy path  Pass
T2  Credit Approved, PO has ship-to and date: ready to ship        Happy path  Pass
T3  Credit Pending: account cannot be marked ready to ship         Edge case   Pass
T4  Credit Rejected: account cannot be marked ready to ship        Edge case   Pass
T5  First PO missing ship-to: no ship date can be promised         Edge case   Pass
T6  First PO missing requested ship date: no ship date promised    Edge case   Pass
T7  Credit status set to Approved by a role other than the
    credit approver: refused                                       Edge case   Pass
T8  Account under $5,000 requested limit, credit Pending:
    credit is NOT auto-approved                                    Edge case   Pass
T9  No screen or report ranks reps or flags "slow" reps            Scope       Pass
T10 No portal, welcome-call automation, or "later" item present    Scope       Pass
```

## Automatic quality check result (before Review)

| Check | Result |
|---|---|
| Tests written from the approved acceptance criteria, not from the build | Pass |
| Happy path and edge cases both run | Pass |
| Each result names the criterion it checks | Pass |

Result: **Passed checks. Waiting for the delivery lead's approval of the test evidence.**

Review note for John: T7 and T8 are the tests that prove the version 1 auto-approval is gone. T3 is the credit hold that protects operations from promising a ship date.
