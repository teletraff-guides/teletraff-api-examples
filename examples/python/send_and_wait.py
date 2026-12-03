"""Send one message from your own account and wait for the final outcome.

Usage: TELETRAFF_TOKEN=... python send_and_wait.py acc_17 example_user "Hi!"
The server paces cold messages by `pace`, so there is no sleep between sends here:
only the polling interval while we wait for one message.
"""
import os
import sys
import time
import uuid

import requests

TT = os.environ.get("TT", "https://teletraff.com/api/public/v1")
H = {"Authorization": f"Bearer {os.environ['TELETRAFF_TOKEN']}"}


def send(account_id, username, text, pace="careful", dry_run=False):
    body = {"account_id": account_id, "to": {"username": username}, "text": text, "pace": pace}
    if dry_run:
        body["dry_run"] = True
    r = requests.post(
        f"{TT}/messages",
        headers={**H, "Idempotency-Key": str(uuid.uuid4())},
        json=body,
        timeout=30,
    )
    r.raise_for_status()
    return r.json()


def wait_final(message_id, every=15):
    """`sent` and `failed` are final; a failed message carries error.code."""
    while True:
        r = requests.get(f"{TT}/messages/{message_id}", headers=H, timeout=30)
        r.raise_for_status()
        m = r.json()
        if m["status"] in ("sent", "failed"):
            return m
        time.sleep(every)


if __name__ == "__main__":
    account_id, username, text = sys.argv[1:4]
    plan = send(account_id, username, text, dry_run=True)
    print("dry run:", plan)
    if input("Send for real? [y/N] ").lower() == "y":
        queued = send(account_id, username, text)
        print("queued:", queued["id"], "scheduled_at:", queued["scheduled_at"])
        print("final:", wait_final(queued["id"]))
