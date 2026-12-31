#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Command-line driver for the Pilot 1 agent-chain demo. Runs fully offline.
Grok Bot routes work and never approves. Three human gates: Spec, Review, Production.

  python3 scripts/chain.py status
  python3 scripts/chain.py reset
  python3 scripts/chain.py specify
  python3 scripts/chain.py spec-gate reject|po-approve|arch-approve
  python3 scripts/chain.py build
  python3 scripts/chain.py verify
  python3 scripts/chain.py review
  python3 scripts/chain.py review-gate reject|approve
  python3 scripts/chain.py release approve|merge
  python3 scripts/chain.py orchestrator-approve   # blocked and logged
  python3 scripts/chain.py audit
  python3 scripts/chain.py auto
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mock import chain  # noqa: E402
from mock import trails  # noqa: E402


def router():
    status, nxt, handed = chain.orchestrator_status()
    print(f"  Orchestrator: Grok Bot — routes work, never approves. Status: {status}. Next: {nxt}. Handed over: {handed}.")


def show_audit():
    label, rows = chain.read_log()
    print(label)
    print(f"{'ID':4} {'stage':16} {'actor':32} {'action':28} {'scope':8} decision")
    for r in rows:
        print(f"{r['event_id']:4} {r['stage']:16} {r['actor'][:32]:32} {r['action'][:28]:28} {r['scope_result']:8} {r['decision']}")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    arg = argv[2] if len(argv) > 2 else None
    try:
        if cmd == "reset":
            chain.reset(); print("Reset to starting state. Previous run archived.")
        elif cmd == "status":
            print(chain.LABEL); print(chain.TITLE); router()
        elif cmd == "audit":
            show_audit()
        elif cmd == "specify":
            chain.run_specify()
            print(chain.LABEL); print("Specify agent wrote the draft spec. 3 checks failed.")
            for c in chain.specify_checks():
                print(f"  [{c['result']:4}] {c['check']}" + (f" - {c['detail']}" if c["detail"] else ""))
            router()
        elif cmd in ("spec-gate", "specify-gate"):
            chain.specify_gate(arg or "reject")
            s = chain.state()
            print(f"Spec gate: {arg}. Product Owner rejected first draft: {s['po_reject']}. "
                  f"Product Owner approved: {s['po_approve']}. Architect approved: {s['arch_approve']}. Gate: {s['specify_gate']}.")
            router()
        elif cmd == "build":
            r = chain.run_build()
            s = chain.state()
            print(chain.LABEL); print(f"Build agent (Cursor) wrote {s['build']}.")
            if r and r.get("denied"):
                print(f"  Access attempt: read {r['denied']} -> DENIED (blocked by the gatekeeper, logged)")
            for c in chain.build_checks("build-v1" if s["build"] == "v1" else "build-v2", s["denied_reviewed"]):
                print(f"  [{c['result']:6}] {c['check']}" + (f" - {c['detail']}" if c["detail"] else ""))
            print("  No Slack approval at Build. Evidence goes to the Review gate.")
            router()
        elif cmd == "verify":
            r = chain.run_verify()
            print(chain.LABEL); print(f"Verify agent ran tests against {r['version']}. The Verify agent is not the builder.")
            for t in r["rows"]:
                print(f"  {t['id']:4} {t['result']:5} {t['criterion']}  ({t['detail']})")
            passed = sum(t["result"] == "Pass" for t in r["rows"])
            print(f"  Result: {passed} of {len(r['rows'])} pass")
            router()
        elif cmd == "review":
            chain.run_review()
            s = chain.state()
            path = "outputs/review/review-report.md" if s["review"] == "findings" else "outputs/review/review-recheck.md"
            print(chain.LABEL)
            print(open(os.path.join(chain.ROOT, path), encoding="utf-8").read())
            router()
        elif cmd == "review-gate":
            chain.review_gate("approve" if arg == "approve" else "reject")
            print(f"Review gate (Slack): {'approved' if arg == 'approve' else 'rejected build v1 on R1, R2 and R3; R4 dismissed with a reason'} by {chain.TECH}.")
            router()
        elif cmd == "release":
            print(chain.LABEL)
            for c in chain.release_criteria():
                print(f"  {c['n']:2} [{'Met' if c['met'] else 'Not met':7}] {c['criterion']}  ({c['evidence']})")
            chain.release("merge" if arg == "merge" else "approve")
            print("Production gate: " + ("release PR merged; release record written" if arg == "merge" else
                  "APPROVED in Slack by John Ranaudo (Delivery Lead). Production approval: simulated. Demo org: Salesforce Developer Edition only."))
            router()
        elif cmd == "orchestrator-approve":
            print(chain.orchestrator_try_approve()["blocked"])
            router()
        elif cmd == "auto":
            chain.reset()
            steps = [["specify"], ["orchestrator-approve"], ["spec-gate", "reject"],
                     ["spec-gate", "po-approve"], ["spec-gate", "arch-approve"],
                     ["build"], ["verify"], ["review"], ["review-gate", "reject"],
                     ["build"], ["verify"], ["review"], ["review-gate", "approve"],
                     ["release", "approve"], ["release", "merge"]]
            for step in steps:
                print(f"\n$ chain.py {' '.join(step)}")
                code = main(["chain.py"] + step)
                if code:
                    return code
            print()
            show_audit()
        else:
            print(__doc__); return 1
    except (chain.StepError, chain.AccessDenied) as e:
        print(f"BLOCKED: {e}")
        return 2
    return 0


if __name__ == "__main__":
    code = main(sys.argv)
    trails.write_files()
    sys.exit(code)
