# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Approved backlog, phase one (the only input the build agent may read)

```text
SAMPLE DATA. Illustrative scenario, not a real client.
Approved at the Spec gate by: Delivery lead, [APPROVER NAME]
Version: approved-backlog-v1

US-1. New-account handoff checklist
- The checklist includes credit application, ship-to address, first PO, and requested ship date.
- A rep can mark each item complete.
- Operations is notified when the checklist is complete.

US-2. Credit and first PO required before shipment
- An account cannot be marked ready to ship unless credit status is Approved.
- Credit status can be set to Approved only by the credit approver role.
- The first PO requires a ship-to and a requested ship date before a ship date is promised.

NOT IN THIS BUILD
- Later: customer portal, inventory, field-tech mobile app, quote logo, newsletter signup
- Not in phase one unless requested: aging view of open handoffs (replaces the leaderboard idea)
- Open decision: welcome call timing (Option A or Option B). Do not build.
```

Note: the line "Credit status can be set to Approved only by the credit approver role" is added at the Spec gate to make US-2 testable. It restates the ops rule in the notes; it does not add scope.
