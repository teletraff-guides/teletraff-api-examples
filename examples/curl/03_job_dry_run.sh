#!/usr/bin/env bash
# Look at a module's input template, then ask what a launch would do (nothing starts).
set -euo pipefail
: "${TELETRAFF_TOKEN:?set TELETRAFF_TOKEN}"
TT="${TT:-https://teletraff.com/api/public/v1}"
MODULE="${1:-checker}"

curl -s "$TT/modules/$MODULE" -H "Authorization: Bearer $TELETRAFF_TOKEN"
echo
curl -s -X POST "$TT/jobs" \
  -H "Authorization: Bearer $TELETRAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"module\":\"$MODULE\",\"inputs\":{\"account-selection\":[\"acc_17\",\"acc_18\"]},\"dry_run\":true}"
echo
