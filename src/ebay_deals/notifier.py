import json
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
            lines.append(f"• {price} — {deal['title']} <{deal['url']}|View>")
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
    urllib.request.urlopen(req)
