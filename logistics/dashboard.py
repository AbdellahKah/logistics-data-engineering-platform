"""Offline dashboard generated exclusively from validated synthetic reports."""
from collections import Counter
from html import escape


def render(reports, cutoff):
    sales, crm, parcels, customers = (reports[k] for k in ('sales','crm','parcels','customers'))
    counts = Counter(p['exception'] for p in parcels)
    active = sum(p['status']=='DELIVERED' for p in parcels)
    team = Counter()
    for row in sales: team[row['team']] += row['mtd_pickups']
    def table(rows):
        if not rows: return '<p>No records</p>'
        keys = list(rows[0]); esc = lambda s: escape(str(s if s is not None else '—'))
        return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(k.replace('_',' ').title())+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in keys)+'</tr>' for row in rows)+'</tbody></table></div>'
    cards = [('Parcels',len(parcels)),('Delivered',active),('Inactive ≥48h',counts['INACTIVE']),('Terminal exceptions',counts['TERMINAL_EXCEPTION']),('CRM portfolio',sum(r['portfolio'] for r in crm)),('MTD pickups',sum(r['mtd_pickups'] for r in sales))]
    card_html = ''.join(f'<article><span>{escape(label)}</span><strong>{value:,}</strong></article>' for label,value in cards)
    bars = ''.join(f'<div class="bar"><span>{escape(k)}</span><div><i style="width:{100*v/max(team.values(),default=1):.1f}%"></i></div><b>{v}</b></div>' for k,v in team.most_common()) if team and max(team.values()) else '<p>No pickups</p>'
    issues = [r for r in parcels if r['exception']!='NONE']
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Logistics Intelligence | Synthetic demo</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f2f5f9;color:#142b40;font:15px system-ui,sans-serif}}main{{max-width:1250px;margin:auto;padding:28px}}header{{border-bottom:2px solid #1e6375;margin-bottom:22px;padding-bottom:12px}}h1{{margin:0;font-size:30px}}h2{{font-size:19px;margin:0 0 16px}}p{{color:#526475}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}}article,section{{background:white;border:1px solid #dbe3eb;border-radius:10px;padding:18px}}article span{{display:block;color:#526475;font-size:13px}}article strong{{display:block;font-size:28px;margin-top:8px}}section{{margin-top:18px}}.bar{{display:grid;grid-template-columns:100px 1fr 50px;gap:12px;align-items:center;margin:12px 0}}.bar div{{background:#e3ebef;height:14px;border-radius:4px}}.bar i{{display:block;background:#19788a;height:14px;border-radius:4px}}.scroll{{overflow:auto;max-height:400px}}table{{border-collapse:collapse;width:100%;white-space:nowrap}}th,td{{padding:10px;text-align:left;border-bottom:1px solid #e2e8f0}}th{{background:#eaf1f4;position:sticky;top:0}}footer{{margin:24px 0;color:#526475;font-size:13px}}</style></head><body><main><header><h1>Logistics Intelligence</h1><p>Independent portfolio demonstration · Synthetic records only · Cutoff {escape(cutoff)}</p></header><div class="cards">{card_html}</div><section><h2>Commercial performance by team</h2>{bars}{table(sales)}</section><section><h2>CRM activity</h2>{table(crm)}</section><section><h2>Parcel exceptions ({len(issues)})</h2>{table(issues)}</section><section><h2>Customer activity</h2>{table(customers)}</section><footer>Fictional data. Not connected to any employer or external system. Customer activity is a reporting-window comparison, not a churn prediction.</footer></main></body></html>'''
