#!/usr/bin/env python3
"""SAMPLE DATA. Illustrative scenario, not a real client.

Run the test agent's T1-T10 against a build version on the local mock org.

  python3 scripts/run_mock_tests.py build-v1
  python3 scripts/run_mock_tests.py build-v2

Exit code 0 if every test passes, 1 otherwise. No Salesforce org needed.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mock import tests_from_criteria as T  # noqa: E402

BUILDS = {"build-v1": "mock.builds.build_v1", "build-v2": "mock.builds.build_v2", "build-v3": "mock.builds.build_v3"}


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "build-v2"
    if version not in BUILDS:
        print(__doc__)
        return 2
    mod = __import__(BUILDS[version], fromlist=["Build"])
    rows = T.run(mod.Build(), include_t11=(version == "build-v3" or "--t11" in sys.argv))
    print("SAMPLE DATA. Illustrative scenario, not a real client.")
    print(f"Tests written from: the approved acceptance criteria. Build under test: {version} (local mock)")
    for r in rows:
        print(f"  {r['id']:4} {r['result']:5} {r['type']:10} {r['criterion']}  ({r['detail']})")
    failed = [r["id"] for r in rows if r["result"] != "Pass"]
    print(f"Result: {len(rows) - len(failed)} of {len(rows)} pass" + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
