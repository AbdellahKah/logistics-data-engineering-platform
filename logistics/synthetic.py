"""Deterministic, wholly fictional fixtures; no external systems accessed."""
from datetime import datetime, timedelta, timezone
import random

UTC = timezone.utc

def generate(seed=42):
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=UTC)
    cutoff = start + timedelta(days=14)
    stamp = lambda d: d.isoformat()
    owners = [{"owner_id": f"REP-{i:02}", "team": f"TEAM-{(i-1)//3+1}", "target": 100} for i in range(1, 7)]
    leads = []
    for i in range(1, 61):
        owner = owners[(i-1)%6]["owner_id"]
        created = start + timedelta(days=rng.randrange(14), hours=8)
        status = rng.choice(["NEW", "NEW", "QUALIFIED", "CONVERTED"])
        leads.append(dict(lead_id=f"LEAD-{i:04}", owner_id=owner, created_at=stamp(created), status=status, updated_at=stamp(created)))
    prior = cutoff - timedelta(days=1)
    first = [dict(x) for x in leads if datetime.fromisoformat(x["created_at"]) < prior]
    for x in leads:
        if x["status"] == "NEW" and datetime.fromisoformat(x["created_at"]) < prior and rng.random() < .5:
            x.update(status="QUALIFIED", updated_at=stamp(prior+timedelta(hours=10)))
    orders, scans = [], []
    for i in range(1, 301):
        pickup = start + timedelta(days=rng.randrange(14), hours=rng.randrange(24))
        parcel = f"PARCEL-{i:05}"
        customer = f"CUSTOMER-{rng.randrange(1,31):03}"
        owner = rng.choice(owners)["owner_id"]
        orders.append(dict(parcel_id=parcel, customer_id=customer, owner_id=owner, pickup_at=stamp(pickup)))
        scans.append(dict(event_id=f"{parcel}-01", parcel_id=parcel, event_at=stamp(pickup), status="PICKED_UP", hub="HUB-A"))
        next_time = pickup + timedelta(hours=12)
        if next_time < cutoff and rng.random() < .9:
            scans.append(dict(event_id=f"{parcel}-02", parcel_id=parcel, event_at=stamp(next_time), status="IN_TRANSIT", hub="HUB-B"))
            end_time = pickup + timedelta(hours=30)
            if end_time < cutoff and rng.random() < .8:
                scans.append(dict(event_id=f"{parcel}-03", parcel_id=parcel, event_at=stamp(end_time), status=rng.choice(["DELIVERED"]*8+["DAMAGED","LOST"]), hub="HUB-B"))
    return {"cutoff": stamp(cutoff), "previous_cutoff": stamp(prior), "owners": owners, "previous_leads": first, "leads": leads, "orders": orders, "scans": scans}
