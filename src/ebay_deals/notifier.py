import json
import urllib.error
import urllib.request


def send_slack(webhook_url: str, search_results: list[dict]) -> None:
    """Send formatted deal notifications to Slack.

    search_results: list of {"name": str, "deals": list[dict]}
    """
    blocks = []
    for group in search_results:
        if not group["deals"]:
            continue
        lines = [f"*{group['name']}* — {len(group['deals'])} new deal(s)"]
        for deal in group["deals"]:
            price = f"${float(deal['price']):.2f}"

            # Buying options
            opts = deal.get("buying_options", [])
            opt_tags = []
            if "FIXED_PRICE" in opts:
                opt_tags.append("Buy Now")
            if "BEST_OFFER" in opts:
                opt_tags.append("Offers")
            if "AUCTION" in opts:
                opt_tags.append("Auction")
            opt_str = " | ".join(opt_tags) if opt_tags else ""

            # Seller info
            pct = deal.get("seller_feedback_pct", "")
            score = deal.get("seller_feedback_score", 0)
            seller = f"{pct}% ({score:,})" if pct else ""

            # Location
            country = deal.get("location_country", "")
            postal = deal.get("location_postal", "")
            loc = f"{postal}, {country}" if postal else country

            # Creation date (just the date portion)
            created = deal.get("created", "")
            if created and "T" in created:
                created = created.split("T")[0]

            # Condition
            condition = deal.get("condition", "")

            # Build detail line
            details = " | ".join(filter(None, [condition, opt_str, f"Seller: {seller}" if seller else "", loc]))
            lines.append(f"• {price} — {deal['title']} <{deal['url']}|View>")
            if details:
                lines.append(f"    {details}")

            # Short description
            desc = deal.get("short_description", "")
            if desc:
                if len(desc) > 150:
                    desc = desc[:147] + "..."
                lines.append(f"    _{desc}_")
        blocks.append("\n".join(lines))

    if not blocks:
        return

    text = "\n\n".join(blocks)
    payload = json.dumps({"text": text}).encode()
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status != 200:
                print(f"Warning: Slack returned HTTP {resp.status}")
    except urllib.error.HTTPError as e:
        print(f"Warning: Slack webhook HTTP error: {e.code} {e.reason}")
    except urllib.error.URLError as e:
        print(f"Warning: Slack webhook network error: {e.reason}")
