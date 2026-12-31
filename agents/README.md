SAMPLE DATA. Illustrative scenario, not a real client.

# Agent instructions and configs

| Agent | Instructions | Scope manifest |
| --- | --- | --- |
| Specify | discovery-agent.md (Specify agent) | scopes/discovery.scope.json |
| Build | build-agent.md | scopes/build.scope.json |
| Verify | test-agent.md (Verify agent) | scopes/test.scope.json |
| Review | read-only Review agent | scopes/review.scope.json |
| Release | release-gate-agent.md | scopes/release.scope.json |

Grok Bot is the orchestrator and never approves.

Planted issues:
1. Spec gate, Specify draft: US-5 portal as a phase-one story.
2. Spec gate, Specify draft: US-4 invented "20% slower" leaderboard.
3. Spec gate, Specify draft: US-3 welcome-call conflict decided for sales.
4. Build v1: credit auto-approval under $5,000. Verify v1 fails T8. Review finding R1.
5. Build v1: sales can read Requested Credit Limit. Review finding R2. T11 checks this on v2.
6. Build v1: restricted sample file read is blocked and logged DENIED. Review finding R3.

There is no separate build-acceptance gate.
