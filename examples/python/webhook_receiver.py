"""Minimal webhook receiver with signature check and de-duplication (standard library only).

Register the public HTTPS URL of this server with POST /webhooks, store the returned `secret`
(it is shown once) in TELETRAFF_WEBHOOK_SECRET and run: python webhook_receiver.py

Deliveries are at least once, so we skip a delivery id we have already seen.
Signature header: X-TeleTraff-Signature: sha256=<hex HMAC-SHA256(secret, "<X-TeleTraff-Timestamp>.<raw body>")>
"""
import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["TELETRAFF_WEBHOOK_SECRET"].encode()
seen = set()  # use a database or Redis in production


def valid(headers, raw_body, tolerance_seconds=300):
    """True when the delivery is signed with our secret and is fresh (timestamp within 300 s of our clock)."""
    timestamp = headers.get("X-TeleTraff-Timestamp", "")
    if not timestamp.isdigit() or abs(time.time() - int(timestamp)) > tolerance_seconds:
        return False
    expected = "sha256=" + hmac.new(SECRET, timestamp.encode() + b"." + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, headers.get("X-TeleTraff-Signature", ""))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not valid(self.headers, raw):
            self.send_response(401)
            self.end_headers()
            return
        delivery = self.headers.get("X-TeleTraff-Delivery")
        if delivery not in seen:
            seen.add(delivery)
            event = json.loads(raw)
            # event = {id, type, created_at, data}; answer 2xx within 10 seconds and do slow work after.
            # Types: message.received, message.sent, message.failed, account.limited, account.messaging_limited,
            # account.frozen, account.session_stopped, account.proxy_failed, account.connection_lost, webhook.test
            print(event["type"], event["id"])
        self.send_response(200)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
