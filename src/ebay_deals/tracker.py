import json
from pathlib import Path

SEEN_PATH = Path(__file__).resolve().parents[2] / "seen.json"


def load_seen() -> set[str]:
    if SEEN_PATH.exists():
        return set(json.loads(SEEN_PATH.read_text()))
    return set()


def save_seen(seen: set[str]) -> None:
    SEEN_PATH.write_text(json.dumps(sorted(seen)))


def filter_new(deals: list[dict], seen: set[str]) -> list[dict]:
    new_deals = [d for d in deals if d["item_id"] not in seen]
    seen.update(d["item_id"] for d in new_deals)
    return new_deals
