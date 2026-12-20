import random
from datetime import datetime, timezone
from app.database import get_collection


def dummy_dashboard() -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "generated_at": now,
        "summary": [
            {"name": "Mass Balance", "value": 100.1, "unit": "wt %", "change": 0.0, "trend": "flat"},
            {"name": "H2/HC", "value": 1.09, "unit": "mol/mol", "change": -0.8, "trend": "down"},
            {"name": "LHSV", "value": 3.61, "unit": "1/h", "change": 0.0, "trend": "flat"},
            {"name": "Net Effluent", "value": 88.0, "unit": "vol %", "change": 0.2, "trend": "up"},
            {"name": "Net Effluent C", "value": 95.9, "unit": "", "change": 0.0, "trend": "flat"},
        ],
        "feed_rate": {"name": "Reconciled Feed Rate", "value": round(5435790 + random.randint(-5000, 5000), 2), "unit": "kg/h"},
        "kpi_table": [
            {"name": "Act WAIT", "status": "Normal", "latest": 52.1, "min": 5.2, "max": 55.0, "baseline": 527338.0, "change": -0.03},
            {"name": "Rx1 Delta", "status": "Normal", "latest": 14.2, "min": 1.4, "max": 14.9, "baseline": 148152.0, "change": -0.55},
            {"name": "Rx2 Delta", "status": "Normal", "latest": 92.3, "min": 9.2, "max": 93.2, "baseline": 932624.0, "change": -0.59},
            {"name": "Average Carbon", "status": "Normal", "latest": 10.1, "min": 1.0, "max": 11.0, "baseline": 1075.0, "change": 2.33},
            {"name": "Spent Catalyst", "status": "Normal", "latest": 3.7, "min": 3.1, "max": 4.1, "baseline": 39538.0, "change": -4.40},
        ],
    }


async def fetch_dashboard() -> dict:
    collection = get_collection("kpi_snapshots")
    document = await collection.find_one(sort=[("generated_at", -1)])
    if document:
        document.pop("_id", None)
        return document
    return dummy_dashboard()


async def save_dashboard_snapshot(snapshot: dict) -> None:
    collection = get_collection("kpi_snapshots")
    await collection.insert_one(snapshot)
