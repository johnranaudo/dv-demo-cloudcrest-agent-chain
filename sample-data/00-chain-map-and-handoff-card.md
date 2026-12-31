# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: The agent chain and the handoff card

Ridgeway Equipment (sample name). Project: new-account onboarding, phase one.

## The chain

```
SAMPLE DATA. Illustrative scenario, not a real client.

[Workshop notes]
      |
      v
(1) Discovery-to-stories agent  -->  GATE 1: Delivery lead approves the backlog
      |
      v
(2) Build agent                -->  GATE 2: Delivery lead approves the build
      |
      v
(3) Test agent                 -->  GATE 3: Delivery lead approves the test evidence
      |
      v
(4) RELEASE GATE: named release approver signs, sample sandbox only
```

No agent approves its own work. No agent starts until the gate before it is approved by a named person.

## The four-check handoff card (shown at every handoff)

| Check | Question |
|---|---|
| 1. What the agent may touch | What can it read? What can it write? What is off limits? |
| 2. Quality check | What must its output pass before a person looks at it? |
| 3. Named human approver | Which person, by role and name, approves or sends it back? |
| 4. Audit trail | What is recorded: inputs, outputs, versions, access attempts, decision, approver, time? |
