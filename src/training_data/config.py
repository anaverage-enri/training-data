"""Central configuration: paths and tuning constants.

No logic beyond partition() — one place to change a path.
"""

from datetime import date
from pathlib import Path

# config.py -> training_data -> src -> repo root
REPO = Path(__file__).resolve().parents[2]

RAW = REPO / "raw"
ACTIVITIES = RAW / "activities"         # <stamp>-<id>.fit and <stamp>-<id>.json
WELLNESS = RAW / "wellness"             # one JSON per day
PROFILE_FILE = RAW / "profile.json"     # zones, thresholds, personal records
TABLES = REPO / "tables"
PLAN = REPO / "plan"                    # one week file per Monday: plan/2026-11-30.json
SCHEMA = REPO / "schema"                # JSON Schemas for the files Claude writes

TOKENSTORE = Path.home() / ".garminconnect"

# Garmin revises history: sleep scores recalculate, training status lags a day,
# and sessions get renamed. Every run re-fetches this many days.
REFRESH_DAYS = 14

RATE_LIMIT_SLEEP = 1.5          # seconds to pause between bursts of API calls


def partition(root: Path, d: date) -> Path:
    """Return root/YYYY/MM/, creating it. GitHub caps a directory at 3,000 entries."""
    p = root / f"{d:%Y}" / f"{d:%m}"
    p.mkdir(parents=True, exist_ok=True)
    return p
