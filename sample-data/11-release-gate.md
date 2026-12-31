# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Release gate

```text
SAMPLE DATA. Illustrative scenario, not a real client.
Release target: sample sandbox only. Nothing is released to any production system.

#  Criterion                                                          Evidence                          Status
1  Backlog approved at Spec gate by a named person                       Spec gate approval, approved-backlog-v1  Met
2  Build approved at Review gate by a named person                         Review gate approval, build-v2            Met
3  Build contains only approved stories                               build-v2, items 1-4                  Met
4  Test evidence approved at Review gate by a named person                 Review gate approval, T1-T10               Met
5  Edge cases passed, including credit hold and no auto-approval      T3, T4, T7, T8                        Met
6  Every denied or out-of-scope access reviewed                       Version 1 denial, reviewed at the Review gate Met
7  Open decision still open and not built                             Welcome call timing, T10             Met
8  Audit trail complete from notes to release gate                    12-audit-log.csv                      Met
9  Rollback version named                                             Previous sandbox state: none (first release)  Met
10 Release approver is a named person, not an agent                   Release approver, [RELEASE APPROVER NAME]     Met

DECISION: Release to sample sandbox.   Signed: Release approver, [RELEASE APPROVER NAME]
```

Outcome line for the close: operations doesn't promise a ship date until credit is approved and the first PO has a ship-to and a requested date, and every handoff has a named approver on the record.
