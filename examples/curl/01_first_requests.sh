#!/usr/bin/env bash
# Who am I, how many accounts do I have, which of them can send a cold message now.
set -euo pipefail
: "${TELETRAFF_TOKEN:?set TELETRAFF_TOKEN}"
TT="${TT:-https://teletraff.com/api/public/v1}"

curl -s "$TT/me" -H "Authorization: Bearer $TELETRAFF_TOKEN"
echo
curl -s "$TT/accounts/summary" -H "Authorization: Bearer $TELETRAFF_TOKEN"
echo
curl -s "$TT/accounts?state=active&sendable=cold" -H "Authorization: Bearer $TELETRAFF_TOKEN"
echo
