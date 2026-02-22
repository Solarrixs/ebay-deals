import json
import os
from pathlib import Path

SEEN_PATH = Path(__file__).resolve().parents[2] / "seen.json"


def load_seen() -> set[str]:
    if SEEN_PATH.exists():
        try:
            return set(json.loads(SEEN_PATH.read_text()))
        except json.JSONDecodeError:
            print(f"Warning: {SEEN_PATH} is corrupted, starting fresh.")
            return set()
    return set()


def save_seen(seen: set[str]) -> None:
    data = json.dumps(sorted(seen))
    tmp = SEEN_PATH.with_suffix('.tmp')
    tmp.write_text(data)
    os.replace(tmp, SEEN_PATH)


def filter_new(deals: list[dict], seen: set[str]) -> list[dict]:
    new_deals = [d for d in deals if d["item_id"] not in seen]
    seen.update(d["item_id"] for d in new_deals)
    return new_deals
