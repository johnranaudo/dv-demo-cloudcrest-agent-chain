#!/usr/bin/env bash
# SAMPLE DATA. Illustrative scenario, not a real client.
# Deploy or validate the build in the Salesforce Developer Edition demo org.
# Dry-run by default: prints the commands and checks the metadata locally. Nothing is sent anywhere.
# Real runs are pinned to the org alias dv-demo-de. A deploy is refused until the Production gate is approved.
#
#   bash scripts/sf_deploy.sh                          # dry run, build v2
#   bash scripts/sf_deploy.sh --version build-v1       # dry run, build v1 (never deployed in the demo)
#   bash scripts/sf_deploy.sh --validate --target-org dv-demo-de   # check-only, needs the demo org
#   bash scripts/sf_deploy.sh --deploy --target-org dv-demo-de     # only after Production gate approval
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
if s.get("release") not in ("approved", "released"):
    print("Refusing: Production gate is not approved."); sys.exit(2)
PY
fi
"$SF" org display --target-org "$ORG" >/dev/null || { echo "Demo org not authorized."; exit 2; }
cd "$SRC"
if [ "$MODE" = validate ]; then
  "$SF" project deploy validate --source-dir force-app --target-org "$ORG"
  RESULT=validated
else
  "$SF" project deploy start --source-dir force-app --target-org "$ORG"
  RESULT=deployed
fi
cd ..
python3 - "$VERSION" "$MODE" "$RESULT" <<'PY'
import json, sys, datetime
from pathlib import Path
version, mode, result = sys.argv[1:4]
path = Path("org-data/org-deploy-audit.jsonl")
path.parent.mkdir(exist_ok=True)
row = {
  "recorded_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M ET"),
  "stage": "Production gate" if mode == "deploy" else "Verify",
  "actor": "John Ranaudo (Delivery Lead)" if mode == "deploy" else "Verify agent",
  "action": "Deploy build" if mode == "deploy" else "Validate build",
  "tool": "Salesforce Developer Edition",
  "target_org_alias": "dv-demo-de",
  "version": version,
  "result": result,
}
with path.open("a", encoding="utf-8") as f:
    f.write(json.dumps(row) + "\n")
print("Audit: recorded", result, version, "tool=Salesforce Developer Edition")
PY
