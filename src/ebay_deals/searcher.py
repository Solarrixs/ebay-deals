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
            "sort": search.get("sort", "price"),
            "limit": 50,
        }
        if "category_ids" in search:
            kwargs["category_ids"] = search["category_ids"]

        deals = []
        try:
            for item in api.buy_browse_search(**kwargs):
                deals.append({
                    "item_id": item.get("item_id", ""),
                    "title": item.get("title", ""),
                    "price": item.get("price", {}).get("value", "0"),
                    "condition": item.get("condition", ""),
                    "url": item.get("item_web_url", ""),
                    "image": item.get("image", {}).get("image_url", ""),
                })
        except eBayError as e:
            print(f"  Warning: search '{search.get('name', '<unnamed>')}' failed: {e}")

        results.append({"name": search["name"], "deals": deals})

    return results
