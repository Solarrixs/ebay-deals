# Usage

## Prerequisites

```bash
source .venv/bin/activate
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `python -m ebay_deals` | Search eBay and print deals to terminal |
| `python -m ebay_deals --notify` | Search + post new deals to Slack |
| `python -m ebay_deals --reset` | Clear seen cache (all deals treated as new) |
| `python -m ebay_deals --reset && python -m ebay_deals --notify` | Reset + re-send everything to Slack |
| `python -m ebay_deals --help` | Show help |

## config.json Reference

```json
{
  "slack_webhook_url": "https://hooks.slack.com/services/...",
  "searches": [
    {
      "name": "Display Name",
      "query": "eBay search query -exclude_term",
      "category_ids": "27386",
      "max_price": 1200,
      "conditions": "NEW,USED",
      "sort": "price"
    }
  ]
}
```

### Search Fields

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Display label for terminal/Slack notifications (not sent to eBay) |
| `query` | Yes | eBay search string. Use `-keyword` to exclude terms |
| `category_ids` | No | eBay category ID to narrow results |
| `max_price` | No | Maximum price in USD. Omit for no limit |
| `conditions` | No | Comma-separated condition filters (see below) |
| `sort` | No | Sort order (see below). Omit for best match |

### Sort Options

| Value | Description |
|-------|-------------|
| *(omit)* | Best match (eBay default) |
| `price` | Lowest price first |
| `-price` | Highest price first |
| `newlyListed` | Newest listings first |
| `endingSoonest` | Auctions ending soonest |
| `distance` | Nearest first (requires zip in ebay_rest.json headers) |

### Condition Options

| Value | Description |
|-------|-------------|
| `NEW` | Brand new |
| `LIKE_NEW` | Open box / like new |
| `VERY_GOOD` | Very good condition |
| `GOOD` | Good condition |
| `ACCEPTABLE` | Acceptable condition |
| `USED` | Used (any) |
| `FOR_PARTS_OR_NOT_WORKING` | For parts / not working |

Combine with commas: `"conditions": "NEW,USED,FOR_PARTS_OR_NOT_WORKING"`

### Common Category IDs

| ID | Category |
|----|----------|
| `175673` | Cell Phones & Smartphones |
| `27386` | Laptops & Netbooks |
| `179` | GPUs / Video Cards |
| `164` | CPUs / Processors |
| `170083` | SSDs |
| `11071` | Motherboards |
| `131486` | RAM |
| `42017` | Monitors |
| `48722` | Microscope Parts |
| `12576` | Business & Industrial |
| `171485` | Cameras & Photo |
| `139971` | Video Games & Consoles |

Find any category ID by browsing eBay and grabbing the number from the URL (e.g. `ebay.com/b/Video-Cards/27386`).

## Slack Notification Fields

Each deal posted to Slack includes:
- Price and title with link
- Condition (New, Used, etc.)
- Buying options (Buy Now, Offers, Auction)
- Seller feedback percentage and score
- Item location (country + postal code)
- Short description (if available, truncated to 150 chars)

## Cron Job (auto-runs every 30 min)

Currently installed:
```
*/30 * * * * cd $HOME/Projects/ebay-deals && $HOME/Projects/ebay-deals/.venv/bin/python -m ebay_deals --notify >> $HOME/Projects/ebay-deals/deals.log 2>&1
```

| Cron command | Description |
|--------------|-------------|
| `crontab -l` | View current cron jobs |
| `crontab -e` | Edit cron jobs |

## Key Files

| File | Description |
|------|-------------|
| `config.json` | Slack webhook + search definitions (gitignored) |
| `config.example.json` | Template for config.json |
| `ebay_rest.json` | eBay API credentials (gitignored) |
| `seen.json` | Cache of already-notified item IDs (gitignored) |
| `deals.log` | Cron output log (gitignored) |
