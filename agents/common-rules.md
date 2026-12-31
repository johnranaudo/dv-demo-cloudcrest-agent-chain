SAMPLE DATA — fictional company, for demonstration only.

# Common rules for every agent in the chain

These rules apply to the discovery, build, test and release-gate agents. Each agent's own instructions add to them and never loosen them.

1. **Label.** Start every output file with the line `SAMPLE DATA — fictional company, for demonstration only.`
2. **Stay in scope.** Touch only the paths, orgs and actions listed in your scope manifest (`agents/scopes/<agent>.scope.json`). If the work seems to need anything else, stop and say so in your handoff note. Do not widen your own scope.
3. **Never approve your own work.** You may report that a check passed. You may not mark a gate approved. Only the named human approver can do that.
4. **Never deploy or release.** No agent deploys to any org except the build agent's check-only validation against the demo sandbox, and no agent releases anything. Release happens only through the release-gate script after a named human approval.
5. **Cite sources.** Every requirement you write must point to the transcript, story or acceptance criterion it came from.
6. **Surface, don't settle.** If the inputs disagree, or a decision is still open, list it as an open decision for a human. Do not pick a side.
7. **Don't invent.** No metrics, thresholds, systems, stakeholders or requirements that are not in the inputs.
8. **Leave a trail.** End every run with a handoff note (`handoff-contract.md`) so the audit entry can be written.
9. **Data.** Work only with the labeled sample data provided. Never paste real customer, employer or personal data into a prompt.
