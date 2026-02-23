# _INDEX.md

File-by-file reference for the ebay-deals repository.

## Source Code — `src/ebay_deals/`

### `__init__.py`
Empty package marker. No exports.

### `__main__.py`
Module runner — imports and calls `main()` from `ebay_deals.main`. Enables `python -m ebay_deals`.

### `main.py`
CLI entrypoint and orchestrator. Parses `--notify` and `--reset` flags via argparse. Loads `config.json` (path resolved via `Path(__file__).resolve().parents[2]`), coordinates the pipeline: load seen cache → search eBay → filter new deals → print results → optionally send Slack notification → save updated seen cache. Checks for placeholder webhook URL containing "YOUR" before sending.

### `searcher.py`
eBay Browse API client. Initializes `ebay_rest.API` from `ebay_rest.json` in the project root. `_build_filter()` constructs eBay filter strings for price range (USD) and item conditions. `search_deals()` runs each configured search with `api.buy_browse_search()` (limit=50), unwraps the `record` key from each result, skips items with empty `item_id`, and returns normalized dicts with keys: `item_id`, `title`, `price`, `condition`, `url`, `image`, `seller_username`, `seller_feedback_pct`, `seller_feedback_score`, `buying_options`, `location_country`, `location_postal`, `created`, `short_description`. Sort defaults to eBay best match when omitted from config.

### `tracker.py`
Deduplication via `seen.json` (a sorted JSON array of item_id strings). `load_seen()` returns a `set[str]`, `save_seen()` writes sorted list back (NOTE: write is not currently atomic — a temp file + `os.replace()` pattern should be used to prevent corruption on crash). `filter_new()` returns deals not in the seen set and **mutates the passed `seen` set in-place** by adding new item IDs — callers must ensure `save_seen()` is called even on exceptions to prevent deduplication data loss.

### `notifier.py`
Slack notification sender. Formats deal groups as Slack mrkdwn text (bold search name, bulleted deals with price, "View" link, condition, buying options, seller feedback, location, and short description). Short descriptions are truncated to 150 chars and italicized. POSTs JSON payload to webhook URL using stdlib `urllib.request` — does **not** use the `slack_sdk` dependency. Silently returns if all groups have zero deals. HTTP errors from Slack are caught and logged as warnings.

## Configuration & Credentials

### `config.json` (gitignored)
Runtime configuration. Contains `slack_webhook_url` (string) and `searches` (array of search objects). Required fields: `name`, `query`. Optional fields: `max_price`, `conditions` (comma-separated), `sort` (omit for best match; `price`/`-price`/`newlyListed`/`endingSoonest`/`distance`), `category_ids`. Copy from `config.example.json`.

### `config.example.json`
Template for `config.json` with placeholder webhook URL and three example searches (Nikon Plan Apo Objectives, RTX 4090, Lab Bioreactors).

### `ebay_rest.json` (gitignored)
eBay API credentials consumed by `ebay_rest` library. Uses a nested structure with three required top-level sections: `applications` (contains `app_id`, `cert_id`, `dev_id`, `redirect_uri`), `users` (contains `email_or_username`, `password`, `scopes`), and `headers` (contains `marketplace_id`, `currency`, `country`, etc.). Sandbox vs production is auto-detected from `cert_id` prefix (`SBX-` or `PRD-`). See [ebay_rest example config](https://github.com/matecsaj/ebay_rest/blob/main/tests/ebay_rest_EXAMPLE.json).

### `seen.json` (gitignored)
Persisted JSON array of item_id strings that have already been notified. Written to project root after each run.

## Build & Project Config

### `pyproject.toml`
Setuptools build config with src-layout. Package `ebay-deals` v0.1.0, requires Python >=3.11. Dependencies: `ebay_rest>=1.0.0`, `slack_sdk>=3.0.0` (**unused** — `notifier.py` uses `urllib.request` directly; kept for future migration). Console script entry point: `ebay-deals = "ebay_deals.main:main"`.

### `.python-version`
Pins Python 3.11 for pyenv.

### `.gitignore`
Ignores `config.json`, `ebay_rest.json`, `seen.json`, `*.log`, `__pycache__/`, `.venv/`, egg-info/dist/build dirs.

## Documentation

### `README.md`
Setup guide: eBay developer account registration, Slack webhook creation, config.json setup, install via `pip install -e .`, CLI usage, and cron job setup (every 30 minutes).

### `NEXT_STEPS.md`
Onboarding checklist covering the same setup steps. Notes that the cron job is already installed. Lists project paths and GitHub remote (`https://github.com/Solarrixs/ebay-deals`).

### `USAGE.md`
Full CLI reference: all commands, config.json field reference, sort/condition/category options, Slack notification fields, and cron setup.

### `CLAUDE.md`
Guidance for Claude Code instances — commands, architecture diagram, key files, and conventions.
