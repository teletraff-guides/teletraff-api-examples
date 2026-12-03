"""Turn listening on for an account and read conversations that changed since a time.

Usage: TELETRAFF_TOKEN=... python read_replies.py acc_17 2026-11-18T00:00:00Z
Field names are listed in llms.txt; check them before building on this sketch.
"""
import os
import sys

import requests

TT = os.environ.get("TT", "https://teletraff.com/api/public/v1")
H = {"Authorization": f"Bearer {os.environ['TELETRAFF_TOKEN']}"}


def listen(account_id):
    r = requests.patch(f"{TT}/accounts/{account_id}", headers=H, json={"api_listen": True}, timeout=30)
    r.raise_for_status()
    return r.json()


def conversations_since(account_id, since):
    cursor = None
    while True:
        params = {"account_id": account_id, "since": since, "limit": 100}
        if cursor:
            params["cursor"] = cursor
        r = requests.get(f"{TT}/conversations", headers=H, params=params, timeout=30)
        r.raise_for_status()
        page = r.json()
        yield from page["data"]
        cursor = page.get("next_cursor")
        if not cursor:
            return


if __name__ == "__main__":
    account_id, since = sys.argv[1:3]
    listen(account_id)
    for c in conversations_since(account_id, since):
        print(c["id"], c["last_direction"], c.get("username"), c["last_message_preview"])
