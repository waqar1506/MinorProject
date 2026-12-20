"""Idempotent database seeding.

The SQLite database is intentionally excluded from version control, so a fresh
deployment starts empty. This module loads the curated Delhi/NCR dataset from
the data/ directory the first time the application boots.
"""
import json
import os
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.drainage import DrainageData
from app.models.rainfall import RainfallData
from app.models.zone import Zone


def _project_root() -> str:
    # backend/app/services/seed.py -> backend -> project root
    return os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )


def _load_json(path: str):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def seed_if_empty(db: Session) -> bool:
    """Seed zones, drainage and rainfall only when the database has no zones.

    Returns True when data was inserted, False when seeding was skipped.
    """
    if db.query(Zone).count() > 0:
        return False

    data_dir = os.path.join(_project_root(), "data")
    zones_file = os.path.join(data_dir, "delhi_zones.json")
    if not os.path.exists(zones_file):
        return False

    for zone in _load_json(zones_file):
        zone.pop("geometry_json", None)
        db.add(Zone(**zone))

    drainage_file = os.path.join(data_dir, "delhi_drainage.json")
    if os.path.exists(drainage_file):
        for pipe in _load_json(drainage_file):
            db.add(DrainageData(**pipe))

    rainfall_file = os.path.join(data_dir, "delhi_rainfall.json")
    if os.path.exists(rainfall_file):
        for record in _load_json(rainfall_file):
            record["timestamp"] = datetime.fromisoformat(record["timestamp"])
            db.add(RainfallData(**record))

    db.commit()
    return True
