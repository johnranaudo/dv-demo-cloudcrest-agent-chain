#!/usr/bin/env bash
# SAMPLE DATA. Illustrative scenario, not a real client.
# Deploy or validate the build in the Salesforce Developer Edition demo org.
# Dry-run by default: prints the commands and checks the metadata locally. Nothing is sent anywhere.
#
#   bash scripts/sf_deploy.sh                          # dry run, build v2
#   bash scripts/sf_deploy.sh --version build-v1       # dry run, build v1 (never deployed in the demo)
#   bash scripts/sf_deploy.sh --validate --target-org dv-demo-de   # check-only, needs approved org
#   bash scripts/sf_deploy.sh --deploy --target-org dv-demo-de     # only after Review gate approval
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=build-v2; MODE=dry; ORG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --version) VERSION="$2"; shift 2 ;;
    --validate) MODE=validate; shift ;;
    --deploy) MODE=deploy; shift ;;
    --target-org) ORG="$2"; shift 2 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
SRC=sfdx; [ "$VERSION" = build-v1 ] && SRC=sfdx-build-v1
SF="${SF_CLI:-sf}"
echo "SAMPLE DATA. Illustrative scenario, not a real client."
echo "Source: $SRC ($VERSION)"
python3 scripts/lint.py >/dev/null && echo "Local metadata check: XML/JSON parse OK"
if [ "$MODE" = dry ]; then
  echo "DRY RUN. Would run, only after approval and only against the demo org:"
  echo "  sf project deploy validate --source-dir force-app --target-org dv-demo-de   (in $SRC)"
  [ "$VERSION" = build-v1 ] && echo "  Note: build v1 is never deployed in the demo."
  exit 0
fi
[ -z "$ORG" ] && { echo "Refusing: --target-org is required."; exit 2; }
[ "$ORG" != dv-demo-de ] && { echo "Refusing: target org must be the demo org alias dv-demo-de."; exit 2; }
if [ "$VERSION" = build-v1 ] && [ "$MODE" = deploy ]; then echo "Refusing: build v1 is never deployed."; exit 2; fi
if [ "$MODE" = deploy ]; then
  python3 - <<'PY'
import sys; sys.path.insert(0, ".")
from mock import chain
s = chain.state()
if s["review_gate"] != "approved":
    print("Refusing: Review gate is not approved."); sys.exit(2)
PY
fi
"$SF" org display --target-org "$ORG" >/dev/null || { echo "Demo org not authorized."; exit 2; }
cd "$SRC"
if [ "$MODE" = validate ]; then "$SF" project deploy validate --source-dir force-app --target-org "$ORG"
else "$SF" project deploy start --source-dir force-app --target-org "$ORG"; fi
