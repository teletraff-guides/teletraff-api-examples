#!/usr/bin/env bash
# Dry run: runs every check (ids, recipient, pace, account state, caps), writes and sends nothing.
# Remove "dry_run":true to send for real. Reuse the same key only to retry the same message.
set -euo pipefail
: "${TELETRAFF_TOKEN:?set TELETRAFF_TOKEN}"
TT="${TT:-https://teletraff.com/api/public/v1}"
ACCOUNT="${1:-acc_17}"
USERNAME="${2:-example_user}"

curl -s -X POST "$TT/messages" \
  -H "Authorization: Bearer $TELETRAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d "{\"account_id\":\"$ACCOUNT\",\"to\":{\"username\":\"$USERNAME\"},\"text\":\"Hi! Saw your post in the design chat, do you still take freelance work?\",\"pace\":\"careful\",\"dry_run\":true}"
echo
