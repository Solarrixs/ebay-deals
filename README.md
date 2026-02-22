# eBay Deal Finder

Automated eBay deal discovery with Slack notifications. Monitors watchlists for PC parts, microscope objectives, lab equipment, and more.

## Known Limitations

- Search results capped at 50 per search — no pagination
- No retry logic — transient eBay API errors silently skip that search group
- No test suite — changes should be manually tested

## Setup

### 1. eBay Developer Account

1. Register at [developer.ebay.com](https://developer.ebay.com)
2. Create an application to get your API keys (App ID, Cert ID, Dev ID)
3. Generate an OAuth token with `buy.browse` scope
4. Create `ebay_rest.json` in the project root with your credentials:

```json
{
  "sandbox": false,
  "app_id": "YOUR_APP_ID",
  "cert_id": "YOUR_CERT_ID",
  "dev_id": "YOUR_DEV_ID",
  "redirect_uri": "YOUR_REDIRECT_URI"
}
```

See the [ebay_rest docs](https://github.com/matecsaj/ebay_rest) for full credential format.

### 2. Slack Webhook

1. Go to [api.slack.com/apps](https://api.slack.com/apps) → **Create New App** → **From scratch**
2. Name it "eBay Deals", pick your workspace
3. Left sidebar → **Incoming Webhooks** → Toggle ON
4. **Add New Webhook to Workspace** → pick a channel (e.g. `#deals`)
5. Copy the webhook URL

### 3. Configuration

```bash
cp config.example.json config.json
```

Edit `config.json` — paste your Slack webhook URL and customize searches:

```json
{
  "slack_webhook_url": "https://hooks.slack.com/services/T.../B.../xxx",
  "searches": [
    {
      "name": "Nikon Plan Apo Objectives",
      "query": "Nikon Plan Apo objective",
      "category_ids": "48722",
      "max_price": 2000,
      "conditions": "USED,FOR_PARTS_OR_NOT_WORKING",
      "sort": "price"
    }
  ]
}
```

**Search fields:**
- `name` — display name for notifications
- `query` — eBay search query
- `category_ids` — (optional) eBay category ID to narrow results
- `max_price` — maximum price in USD
- `conditions` — comma-separated: `NEW`, `USED`, `FOR_PARTS_OR_NOT_WORKING`
- `sort` — sort order: `price`, `-price`, `newlyListed`

### 4. Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 5. Run

```bash
# Print deals to stdout
python -m ebay_deals

# Print + send Slack notification
python -m ebay_deals --notify

# Reset seen cache (re-alert on everything)
python -m ebay_deals --reset
```

### 6. Cron (every 30 minutes)

```bash
crontab -e
```

Add:

```
*/30 * * * * cd $HOME/Projects/ebay-deals && $HOME/Projects/ebay-deals/.venv/bin/python -m ebay_deals --notify >> $HOME/Projects/ebay-deals/deals.log 2>&1
```
