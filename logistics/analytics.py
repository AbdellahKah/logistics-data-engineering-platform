"""Pure analytics with explicit time windows and stable record identities."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta


def dt(value):
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError("timestamps must be timezone-aware")
    return t


def unique(rows, key):
    result = {}
    for row in rows:
        ident = row[key]
        if ident in result and result[ident] != row:
            raise ValueError(f"conflicting duplicate {key}")
        result[ident] = row
    return list(result.values())


def analyze(data):
    cutoff, prior = dt(data['cutoff']), dt(data['previous_cutoff'])
    if prior >= cutoff:
        raise ValueError('invalid snapshot interval')
    owners = {x['owner_id']: x for x in unique(data['owners'], 'owner_id')}
    leads = unique(data['leads'], 'lead_id')
    old = {x['lead_id']: x for x in unique(data['previous_leads'], 'lead_id')}
    orders = unique(data['orders'], 'parcel_id')
    scans = unique(data['scans'], 'event_id')
    parcel_ids = {o['parcel_id'] for o in orders}
    for row in leads + list(old.values()) + orders:
        if row['owner_id'] not in owners:
            raise ValueError('unknown owner')
    for row in leads + list(old.values()):
        if row['status'] not in {'NEW','QUALIFIED','CONVERTED'}:
            raise ValueError('invalid lead status')
        if dt(row['created_at']) > dt(row['updated_at']):
            raise ValueError('lead updated before creation')
    if any(dt(x['updated_at']) >= cutoff for x in leads) or any(dt(x['updated_at']) >= prior for x in old.values()):
        raise ValueError('lead snapshot contains future activity')
    if any(dt(x['pickup_at']) >= cutoff for x in orders):
        raise ValueError('order after cutoff')
    if any(x['parcel_id'] not in parcel_ids for x in scans):
        raise ValueError('orphan parcel scan')
    if any(x['status'] not in {'PICKED_UP','IN_TRANSIT','DELIVERED','DAMAGED','LOST','RETURNED'} for x in scans):
        raise ValueError('invalid scan status')
    crm = {i: dict(owner_id=i, portfolio=0, created=0, maintained=0, converted=0) for i in owners}
    for row in leads:
        s = crm[row['owner_id']]; s['portfolio'] += 1
        created = prior <= dt(row['created_at']) < cutoff
        changed = row['lead_id'] in old and row != old[row['lead_id']] and prior <= dt(row['updated_at']) < cutoff
        s['created'] += int(created)
        s['maintained'] += int((created and row['status'] != 'NEW') or changed)
        s['converted'] += int(row['status'] == 'CONVERTED')
    month_start = cutoff.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    # A midnight cutoff on the first day belongs to the month just ended.
    if month_start == cutoff:
        month_start = (cutoff - timedelta(days=1)).replace(day=1)
    report_start = cutoff - timedelta(days=3 if cutoff.weekday() == 0 else 1)
    mtd = Counter(o['owner_id'] for o in orders if month_start <= dt(o['pickup_at']) < cutoff)
    recent = Counter(o['owner_id'] for o in orders if report_start <= dt(o['pickup_at']) < cutoff)
    sales = []
    for i, owner in owners.items():
        if owner['target'] <= 0:
            raise ValueError('target must be positive')
        sales.append(dict(owner_id=i, team=owner['team'], period_pickups=recent[i], mtd_pickups=mtd[i], target=owner['target'], attainment=round(mtd[i]/owner['target'], 4)))
    team_total = Counter()
    for row in sales: team_total[row['team']] += row['mtd_pickups']
    sales.sort(key=lambda x: (-team_total[x['team']], x['team'], -x['mtd_pickups'], x['owner_id']))
    scans_by = defaultdict(list)
    pickup_by = {o['parcel_id']: dt(o['pickup_at']) for o in orders}
    for event in scans:
        if dt(event['event_at']) < pickup_by[event['parcel_id']]:
            raise ValueError('scan before pickup')
        if dt(event['event_at']) < cutoff:
            scans_by[event['parcel_id']].append(event)
    terminal = {'DELIVERED','RETURNED','DAMAGED','LOST'}
    parcel = []
    for order in orders:
        events = scans_by[order['parcel_id']]
        last = max(events, key=lambda e: (dt(e['event_at']), e['event_id'])) if events else None
        age = (cutoff - dt(last['event_at'])).total_seconds()/3600 if last else None
        status = last['status'] if last else 'NO_SCAN'
        parcel.append(dict(parcel_id=order['parcel_id'], customer_id=order['customer_id'], status=status, last_scan=last['event_at'] if last else None, inactive_hours=round(age,2) if age is not None else None, exception='UNKNOWN_SCAN' if not last else 'TERMINAL_EXCEPTION' if status in {'DAMAGED','LOST'} else 'INACTIVE' if status not in terminal and age >= 48 else 'NONE'))
    current, previous = Counter(), Counter()
    for o in orders:
        time = dt(o['pickup_at'])
        if cutoff-timedelta(days=7) <= time < cutoff: current[o['customer_id']] += 1
        elif cutoff-timedelta(days=14) <= time < cutoff-timedelta(days=7): previous[o['customer_id']] += 1
    customers = [dict(customer_id=i, prior_pickups=previous[i], current_pickups=current[i], activity='INACTIVE' if previous[i] and not current[i] else 'NEW_IN_WINDOW' if current[i] and not previous[i] else 'ACTIVE') for i in sorted(set(current)|set(previous))]
    return {'crm': list(crm.values()), 'sales': sales, 'parcels': parcel, 'customers': customers}
