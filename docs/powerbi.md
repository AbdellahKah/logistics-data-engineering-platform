# BI integration (synthetic data only)

After publishing a demo batch into PostgreSQL, run `python -m logistics.bi` from the repository root with `LOGISTICS_DATABASE` set to your demo DSN. This installs four typed historical and four latest-snapshot views in schema `bi`. Use the latest views by default; summing multiple snapshots would overcount portfolios and month-to-date metrics.

For Power BI Desktop on Windows, connect using the PostgreSQL connector to the host and port reachable from Windows. The Compose default binds only to the Docker host loopback at port 55432; do not expose the database to the public internet. Alternatively transfer only the generated synthetic CSVs and import them locally in Power BI. Set numeric, timestamp and text types explicitly for CSVs.

Optional read-only login: in a fresh dedicated demo instance, execute `sql/create_bi_reader.sql` interactively with `psql` as the database owner. The password prompt sets a local password. The role gets SELECT on the BI views, not on source tables. Do not use this script in a shared database or change existing roles. Revoke any unrelated grants if you customize the instance.

Import or rename `bi.latest_crm`, `bi.latest_sales`, `bi.latest_parcels`, `bi.latest_customers` to `CRM`, `Sales`, `Parcels`, `Customers`. Use one report page per domain; do not create many-to-many relationships between aggregate snapshots. For a historical report, use the four historical views and filter to a single cutoff for snapshot measures.

Suggested DAX measures (latest views):

```dax
Portfolio = SUM(CRM[portfolio])
Leads Created = SUM(CRM[created])
Leads Maintained = SUM(CRM[maintained])
Converted Portfolio = SUM(CRM[converted])
MTD Pickups = SUM(Sales[mtd_pickups])
Target = SUM(Sales[target])
Attainment = DIVIDE([MTD Pickups], [Target])
Parcel Count = COUNTROWS(Parcels)
Inactive Parcels = CALCULATE([Parcel Count], Parcels[exception] = "INACTIVE")
Terminal Exceptions = CALCULATE([Parcel Count], Parcels[exception] = "TERMINAL_EXCEPTION")
Inactive Customers = CALCULATE(COUNTROWS(Customers), Customers[activity] = "INACTIVE")
```

Suggested visuals: KPI cards, owner/team matrix, parcel exception distribution, customer activity breakdown, detail tables with cutoff and stable synthetic IDs. A native PBIX/PBIP has not been built or tested; these are implementation instructions, not a finished Power BI report.
