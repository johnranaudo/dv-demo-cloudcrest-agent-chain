#!/usr/bin/env bash
# SAMPLE DATA. Illustrative scenario, not a real client.
# Run the test agent's Apex tests. Dry-run by default: runs the local mock tests instead.
#
#   bash scripts/sf_test.sh                                  # dry run: local mock, build v2
#   bash scripts/sf_test.sh --version build-v1               # dry run: local mock, build v1 (T8 fails)
#   bash scripts/sf_test.sh --target-org dv-demo-de          # real run in the approved demo org
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=build-v2; ORG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --version) VERSION="$2"; shift 2 ;;
    --target-org) ORG="$2"; shift 2 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
echo "SAMPLE DATA. Illustrative scenario, not a real client."
if [ -z "$ORG" ]; then
  echo "DRY RUN (no org): running T1-T10 on the local mock."
  python3 scripts/run_mock_tests.py "$VERSION"
  exit $?
fi
[ "$ORG" != dv-demo-de ] && { echo "Refusing: target org must be the demo org alias dv-demo-de."; exit 2; }
SF="${SF_CLI:-sf}"
"$SF" org display --target-org "$ORG" >/dev/null || { echo "Demo org not authorized."; exit 2; }
cd sfdx && "$SF" apex run test --target-org "$ORG" --tests HandoffReadinessServiceTest --code-coverage --result-format human --wait 20
