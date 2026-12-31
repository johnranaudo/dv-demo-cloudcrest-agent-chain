# SAMPLE DATA. Illustrative scenario, not a real client.

# SAMPLE: Agent charters (scope and permissions)

These are the demo's rules for each agent. They are delivery rules, not a product configuration.

## 1. Discovery-to-stories agent
- **May read:** `01-discovery-notes.md` only.
- **May write:** a draft backlog in its own output area only.
- **May not:** approve the backlog, change the notes, start a build, or read any other file.
- **Quality check before the Spec gate:** every story traces to a line in the notes; later-phase items are listed separately, not written as phase-one stories; conflicts are listed as open decisions, not resolved; no metric or threshold that isn't in the notes; every story has testable acceptance criteria.
- **Approver:** Delivery lead, [APPROVER NAME]. In the recording, John acts as the delivery lead.

## 2. Build agent
- **May read:** `05-approved-backlog.md` only.
- **May write:** the sample build folder only (`build/`), as a new version each time.
- **May not:** read the notes, read the draft backlog, read `restricted/`, deploy anywhere, or approve its own build.
- **Quality check before the Review gate:** every built item traces to an approved story; nothing built from the "later" list or the open decision; no behavior that isn't in the approved acceptance criteria; no denied or out-of-scope access left unreviewed.
- **Approver:** Delivery lead, [APPROVER NAME].

## 3. Test agent
- **May read:** the approved build version and `05-approved-backlog.md` (the acceptance criteria).
- **May write:** test results in its own output area only.
- **May not:** change the build, change the acceptance criteria, read `restricted/`, or approve release.
- **Quality check before Review:** tests are written from the approved acceptance criteria, not from the build; happy path and edge cases both run; each result names the criterion it checks.
- **Approver:** Delivery lead, [APPROVER NAME].

## 4. Release gate (a checklist, not an agent)
- **Inputs:** approved backlog, approved build version, approved test results, audit log.
- **Decision:** release to the sample sandbox, or hold.
- **Approver:** Release approver, [RELEASE APPROVER NAME]. In the recording, John signs.
