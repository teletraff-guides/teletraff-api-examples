# TeleTraff API examples: Telegram messaging API with curl and Python (2026)

Small, copy-paste examples for the [TeleTraff](https://teletraff.com/en) public API: send a first message from your own Telegram account, wait for the result, read replies and start module jobs. The server paces cold messages for you, so these scripts never sleep between sends.

TeleTraff is a Telegram growth panel (AI comments, inviting, DM outreach, account warm-up, parsers). The API and the MCP server give your CRM, script or AI agent the same controls as the panel. There is a free 3-day trial: [teletraff.com/en/free-trial](https://teletraff.com/en/free-trial).

- Full reference for people and agents: [llms.txt](https://teletraff.com/api/public/v1/llms.txt)
- OpenAPI 3: [openapi.json](https://teletraff.com/api/public/v1/openapi.json)
- MCP server for Claude, Cursor and other agents: `https://teletraff.com/api/public/mcp` (setup: [teletraff-mcp](https://github.com/teletraff-guides/teletraff-mcp))
- Module guides: [teletraff-guides.github.io](https://teletraff-guides.github.io)

Last checked against the live `llms.txt`: 2026-12-03.

## Setup

Create a token in the panel (Settings, then API and MCP).

```bash
export TELETRAFF_TOKEN="tg_sk_live_..."
export TT="https://teletraff.com/api/public/v1"
```

The API allows 60 requests per 60 seconds. On 429, wait for the number of seconds in `Retry-After`.

## First requests

```bash
curl -s "$TT/me" -H "Authorization: Bearer $TELETRAFF_TOKEN"
curl -s "$TT/accounts/summary" -H "Authorization: Bearer $TELETRAFF_TOKEN"
curl -s "$TT/accounts?state=active&sendable=cold" -H "Authorization: Bearer $TELETRAFF_TOKEN"
```

## Send one message, dry run first

```bash
curl -s -X POST "$TT/messages" \
  -H "Authorization: Bearer $TELETRAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"account_id":"acc_17","to":{"username":"example_user"},"text":"Hi! Saw your post in the design chat, do you still take freelance work?","pace":"careful","dry_run":true}'
```

Drop `"dry_run":true` to send for real. Keep the same `Idempotency-Key` when you retry: the same key with the same body returns the same message and never sends twice. The same key with a different body returns 409 `idempotency_conflict`.

## Python: send and wait for the outcome

```python
import os, time, uuid, requests

TT = os.environ["TT"]
H = {"Authorization": f"Bearer {os.environ['TELETRAFF_TOKEN']}"}

def send(account_id, username, text, pace="careful"):
    r = requests.post(
        f"{TT}/messages",
        headers={**H, "Idempotency-Key": str(uuid.uuid4())},
        json={"account_id": account_id, "to": {"username": username}, "text": text, "pace": pace},
    )
    r.raise_for_status()
    return r.json()

def wait_final(message_id, every=15):
    while True:
        m = requests.get(f"{TT}/messages/{message_id}", headers=H).json()
        if m["status"] in ("sent", "failed"):
            return m
        time.sleep(every)
```

## Read replies

Turn listening on for the sending account, then poll conversations or use webhooks.

```python
requests.patch(f"{TT}/accounts/acc_17", headers=H, json={"api_listen": True})
since = "2026-11-18T00:00:00Z"
new = requests.get(f"{TT}/conversations", headers=H, params={"account_id": "acc_17", "since": since}).json()
```

Field names in the responses are listed in `llms.txt`; check them before you build on this sketch.

## Pace presets

You choose the tempo only by `pace`. Raw delays are refused.

| pace | pause between cold messages, s | cold per account per hour | cold per account per day |
|---|---|---|---|
| `careful` (default) | 90-113 | 5 | 20 |
| `balanced` | 45-56 | 10 | 40 |
| `fast` | 20-24 | 20 | 80 |

A cold message (first contact, or the account wrote last) waits for the pause and counts against the caps. A reply goes out within seconds and spends no cap. Above a cap the message is queued, not refused.

## Webhooks instead of polling

`POST /webhooks` registers an endpoint, up to 5 per workspace. Events: `message.received`, `message.sent`, `message.failed`, `account.limited`, `account.messaging_limited`, `account.frozen`, `account.session_stopped`, `account.proxy_failed`, `account.connection_lost`, `webhook.test`. Delivery is at least once, so deduplicate by the `X-TeleTraff-Delivery` header. Verify `X-TeleTraff-Signature`, an HMAC-SHA256 of `"<timestamp>.<raw body>"`, and reject a timestamp more than 300 seconds from your clock. Answer any 2xx within 10 seconds; failed deliveries are retried. A ready receiver is in [`examples/python/webhook_receiver.py`](examples/python/webhook_receiver.py).

## Module jobs

`GET /modules/{module}` returns the input template. Start with `POST /jobs` and `"dry_run": true`, read `would_start` and `blockers`, then start for real and follow `GET /jobs/{job_id}`. A created job is not a finished job: report from its counters. See [`examples/python/start_job.py`](examples/python/start_job.py).

## What the API will not do

- Send the same message twice, or resend blind when the outcome is unknown.
- Let you set your own delays. Pacing per account happens on the server, so do not add a loop on top.
- Lift a Telegram limit. FloodWait is waited out; after PeerFlood the account stops sending and you get `account.limited`. Numbers worth knowing: [telegram-limits-2026](https://github.com/teletraff-guides/telegram-limits-2026).

## Files

| Path | What |
|---|---|
| [`examples/curl/`](examples/curl) | the curl calls from this README as scripts |
| [`examples/python/`](examples/python) | send and wait, read replies, webhook receiver, start a job |

## License

MIT
