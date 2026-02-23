from ebay_rest import API as eBayAPI, Error as eBayError
from pathlib import Path

CREDS_PATH = Path(__file__).resolve().parents[2] / "ebay_rest.json"


def _build_filter(search: dict) -> str:
    parts = []
    if "max_price" in search:
        parts.append(f"price:[0..{search['max_price']}]")
        parts.append("priceCurrency:USD")
    if "conditions" in search:
        conds = search["conditions"]
        if isinstance(conds, list):
            conds = "|".join(conds)
        else:
            conds = conds.replace(",", "|")
        parts.append(f"conditions:{{{conds}}}")
    return ",".join(parts)


def search_deals(searches: list[dict]) -> list[dict]:
    """Run all configured searches against the eBay Browse API.

    Returns list of {"name": str, "deals": list[dict]} per search.
    """
    try:
        api = eBayAPI(
            path=str(CREDS_PATH.parent),
            key_pair="ebay_rest",
        )
    except (eBayError, FileNotFoundError) as e:
        raise SystemExit(f"eBay API init failed — check ebay_rest.json: {e}")

    results = []
    for search in searches:
        filter_str = _build_filter(search)
        kwargs = {
            "q": search["query"],
            "filter": filter_str,
            "limit": 50,
        }
        if search.get("sort"):
            kwargs["sort"] = search["sort"]
        if "category_ids" in search:
            kwargs["category_ids"] = search["category_ids"]

        deals = []
        try:
            for item in api.buy_browse_search(**kwargs):
                record = item.get("record", item)
                item_id = record.get("item_id", "")
                if not item_id:
                    continue
                seller = record.get("seller") or {}
                location = record.get("item_location") or {}
                buying_options = record.get("buying_options") or []
                deals.append({
                    "item_id": item_id,
                    "title": record.get("title", ""),
                    "price": record.get("price", {}).get("value", "0"),
                    "condition": record.get("condition", ""),
                    "url": record.get("item_web_url", ""),
                    "image": record.get("image", {}).get("image_url", ""),
                    "seller_username": seller.get("username", ""),
                    "seller_feedback_pct": seller.get("feedback_percentage", ""),
                    "seller_feedback_score": seller.get("feedback_score", 0),
                    "buying_options": buying_options,
                    "location_country": location.get("country", ""),
                    "location_postal": location.get("postal_code", ""),
                    "created": record.get("item_creation_date", ""),
                    "short_description": record.get("short_description") or "",
                })
        except eBayError as e:
            print(f"  Warning: search '{search.get('name', '<unnamed>')}' failed: {e}")

        results.append({"name": search["name"], "deals": deals})

    return results
