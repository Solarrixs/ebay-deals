# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## File Index

Always read `_INDEX.md` at the project root for a file-by-file description of every module, config file, and document in this repo. Consult it before navigating unfamiliar files.

## Project Overview

eBay deal finder CLI that monitors eBay listings matching configurable searches, deduplicates with a local seen cache, and sends new deal notifications to Slack via webhook.

## Commands

See `USAGE.md` for the full CLI reference, config options, and cron setup.

```bash
# Activate virtual environment
source .venv/bin/activate

# Run deal search (stdout only)
python -m ebay_deals

# Run with Slack notification
python -m ebay_deals --notify

# Clear seen item cache
python -m ebay_deals --reset

# Install in development mode
pip install -e .
```

No tests or linting are configured.

## Architecture

```
main.py  →  load config.json
         →  searcher.py  →  eBay Browse API (via ebay_rest library, authenticated with ebay_rest.json)
         →  tracker.py   →  filter new deals against seen.json, mutates seen set in-place
         →  notifier.py  →  POST to Slack webhook (uses stdlib urllib.request, not slack_sdk)
         →  tracker.py   →  persist updated seen.json
```

All source lives in `src/ebay_deals/` using setuptools src-layout. The entry point is `ebay_deals.main:main`.

## Key Files

- `config.json` — runtime config: Slack webhook URL + search definitions (gitignored; see `config.example.json`)
- `ebay_rest.json` — eBay API credentials (gitignored); must use nested `applications`/`users`/`headers` structure required by `ebay_rest` library
- `seen.json` — persisted set of already-notified item IDs (gitignored)
- Config path resolution uses `Path(__file__).resolve().parents[2]` to find project root from inside `src/ebay_deals/`

## Conventions

- `slack_sdk` is declared as a dependency but currently unused; notifications use `urllib.request` directly
- `tracker.filter_new()` mutates the passed `seen` set as a side effect while returning filtered deals
- Runs on a 30-minute cron schedule with `--notify` flag

## Known Issues / Gotchas

- `tracker.filter_new()` mutates the `seen` set in-place as a side effect — callers must ensure `save_seen()` runs even on exceptions
- `seen.json` should be written atomically (temp file + `os.replace()`) to prevent corruption
- `slack_sdk` is in `pyproject.toml` but unused — `notifier.py` uses `urllib.request` directly
- eBay search results are hard-capped at `limit=50` with no pagination
- `ebay_rest` API wraps each search result in a `record` key — `searcher.py` unwraps this via `item.get("record", item)`
- Items with empty `item_id` are skipped to prevent `""` polluting `seen.json`
- No test suite exists — changes should be manually tested
