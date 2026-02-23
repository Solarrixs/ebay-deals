import argparse
import json
from pathlib import Path

from ebay_deals.searcher import search_deals
from ebay_deals.tracker import load_seen, save_seen, filter_new
from ebay_deals.notifier import send_slack

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.json"


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        raise SystemExit(
            f"Config not found at {CONFIG_PATH}\n"
            "Copy config.example.json → config.json and fill in your values."
        )
    try:
        return json.loads(CONFIG_PATH.read_text())
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {CONFIG_PATH}: {e}")


def main():
    parser = argparse.ArgumentParser(description="eBay Deal Finder")
    parser.add_argument("--notify", action="store_true", help="Send Slack notifications")
    parser.add_argument("--reset", action="store_true", help="Clear seen items cache")
    args = parser.parse_args()

    config = load_config()

    if args.reset:
        seen = set()
        save_seen(seen)
        print("Cleared seen items cache.")
        return

    seen = load_seen()
    results = search_deals(config["searches"])

    total_new = 0
    notify_results = []
    for group in results:
        new_deals = filter_new(group["deals"], seen)
        total_new += len(new_deals)
        notify_results.append({"name": group["name"], "deals": new_deals})

        if new_deals:
            print(f"\n{group['name']} — {len(new_deals)} new deal(s)")
            for deal in new_deals:
                opts = deal.get("buying_options", [])
                opt_tags = []
                if "FIXED_PRICE" in opts:
                    opt_tags.append("Buy Now")
                if "BEST_OFFER" in opts:
                    opt_tags.append("Offers")
                if "AUCTION" in opts:
                    opt_tags.append("Auction")

                pct = deal.get("seller_feedback_pct", "")
                score = deal.get("seller_feedback_score", 0)
                seller = f"{pct}% ({score:,})" if pct else "N/A"

                print(f"  ${float(deal['price']):.2f} — {deal['title']}")
                print(f"    {deal.get('condition', '')} | {' | '.join(opt_tags)} | Seller: {seller} | {deal.get('location_country', '')}")
                print(f"    {deal['url']}")

    if total_new == 0:
        print("No new deals found.")

    try:
        if args.notify and total_new > 0:
            webhook = config.get("slack_webhook_url", "")
            if not webhook or "YOUR" in webhook:
                print("Warning: Slack webhook not configured, skipping notification.")
            else:
                send_slack(webhook, notify_results)
                print(f"\nSent {total_new} deal(s) to Slack.")
    finally:
        save_seen(seen)


if __name__ == "__main__":
    main()
