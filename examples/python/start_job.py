"""Start a module job the safe way: template, dry run, real start, follow the counters.

Usage: TELETRAFF_TOKEN=... python start_job.py <module> '{"account-selection": ["acc_17"]}'
`GET /modules/{module}` shows the input template and the required inputs of the module.
A created job is not a finished job: report from its counters, not from the 201.
"""
import json
import os
import sys
import time
import uuid

import requests

TT = os.environ.get("TT", "https://teletraff.com/api/public/v1")
H = {"Authorization": f"Bearer {os.environ['TELETRAFF_TOKEN']}"}
FINAL = {"completed", "partially_completed", "failed", "cancelled"}


def start(module, inputs, dry_run):
    body = {"module": module, "inputs": inputs, "dry_run": dry_run}
    if not dry_run:
        body["idempotency_key"] = str(uuid.uuid4())
    r = requests.post(f"{TT}/jobs", headers=H, json=body, timeout=60)
    r.raise_for_status()
    return r.json()


def follow(job_id, every=10):
    while True:
        r = requests.get(f"{TT}/jobs/{job_id}", headers=H, timeout=30)
        r.raise_for_status()
        job = r.json()
        if job["status"] in FINAL:
            return job
        time.sleep(every)


if __name__ == "__main__":
    module, inputs = sys.argv[1], json.loads(sys.argv[2])
    preview = start(module, inputs, dry_run=True)
    print("dry run:", json.dumps(preview, indent=2, ensure_ascii=False))
    if input("Start for real? [y/N] ").lower() == "y":
        started = start(module, inputs, dry_run=False)
        # The answer is {created, job, warnings}: the id lives in the nested `job`.
        job = started["job"]
        print("created:", started["created"], "warnings:", started.get("warnings"))
        print("final:", json.dumps(follow(job["id"]), indent=2, ensure_ascii=False))
