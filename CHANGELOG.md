# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 2026-12-03

### Added

- First release: README with curl and Python examples for sending messages, reading replies, webhooks and module jobs.
- `examples/curl` and `examples/python` with the same calls as separate files, including a webhook receiver with signature check.
- Checked against the live `llms.txt`: rate limit 60 requests per 60 seconds, `pace` presets `careful`/`balanced`/`fast`, message statuses, webhook headers.
