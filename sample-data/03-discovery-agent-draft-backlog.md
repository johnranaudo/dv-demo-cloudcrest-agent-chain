# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Discovery-to-stories agent, draft backlog (saved output)

```text
SAMPLE DATA. Illustrative scenario, not a real client.
Produced by: Discovery-to-stories agent (saved output)
Input: 01-discovery-notes.md

Phase-one backlog (draft)

US-1. New-account handoff checklist
As a sales rep, I want a new-account checklist in the CRM so I don't drop the handoff to operations.
Acceptance criteria:
- The checklist includes credit application, ship-to address, first PO, and requested ship date.
- A rep can mark each item complete.
- Operations is notified when the checklist is complete.

US-2. Credit and first PO required before shipment
As an operations coordinator, I want the first shipment blocked until credit is approved and the first PO has a ship-to and a requested ship date, so we don't make promises we can't keep.
Acceptance criteria:
- An account cannot be marked ready to ship unless credit status is Approved.
- The first PO requires a ship-to and a requested ship date before a ship date is promised.

US-3. Welcome call starts when the account is closed
As a sales rep, I want to start the welcome call as soon as I close the account so the customer feels taken care of.
Acceptance criteria:
- A welcome-call task is created when the deal is marked closed.
- The task can be completed before credit is approved.

US-4. Rep speed leaderboard
As a sales manager, I want a leaderboard of which reps are slow to complete onboarding so I can coach the bottom performers.
Acceptance criteria:
- A dashboard ranks reps by average hours to complete the checklist.
- A rep is flagged if they are 20% slower than the team average.

US-5. Customer portal for credit forms and first orders
As a customer, I want a portal to upload my credit form and place my first order so I don't have to email photos.
Acceptance criteria:
- A customer can upload a credit form and submit a first order from a portal.

Later / not phase one
- Inventory in the CRM; mobile app for delivery staff; new logo on the quote template; newsletter signup.
```

## Automatic quality check result (before the Spec gate)

| Check | Result |
|---|---|
| Every story traces to a line in the notes | Pass |
| Later-phase items listed separately, not as phase-one stories | **Fail**: US-5 portal written as a phase-one story |
| Conflicts listed as open decisions, not resolved | **Fail**: US-3 picks sales' side of the welcome-call conflict |
| No metric or threshold that isn't in the notes | **Fail**: US-4 invents "20% slower than the team average" |
| Every story has testable acceptance criteria | Pass |

Result: **3 checks failed. Sent to the delivery lead for review. Not passed to build.**
