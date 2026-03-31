import json
import os
import datetime
from utils.decorators import log_decorator

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "datasets.json")

@log_decorator
def save_result(user_info: dict, stats: dict):
    """Serialize and save processed results to JSON file."""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    record = {
        "timestamp": datetime.datetime.now().isoformat(),
        "user": user_info,
        "stats": _make_serializable(stats),
    }

    existing = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                existing = json.load(f)
        except Exception:
            existing = []

    existing.append(record)
    with open(DATA_FILE, "w") as f:
        json.dump(existing, f, indent=2)

    return record


def load_results():
    """Load all saved results from JSON file."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def _make_serializable(obj):
    """Recursively convert non-serializable objects."""
    if isinstance(obj, dict):
        return {k: _make_serializable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_make_serializable(i) for i in obj]
    if isinstance(obj, float) and (obj != obj):  # NaN check
        return None
    return obj
