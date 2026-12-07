# Logistics Data Engineering Platform

An independent, synthetic-data portfolio demonstration of common logistics data engineering, commercial reporting and parcel exception monitoring patterns. It is not a copy of a former employer's production systems, and is not affiliated with any logistics company.

## Architecture

```mermaid
flowchart LR
  A[Local fixtures or loopback mock REST API] --> B[Validation and deduplication]
  B --> C[CRM snapshot analytics]
  B --> D[Commercial performance]
  B --> E[Parcel inactivity]
  B --> F[Customer activity]
  C & D & E & F --> G[Transactional snapshot store]
  C & D & E & F --> H[CSV and optional Excel]
  H --> I[Offline HTML dashboard / BI import]
```

## Quick start

Requires Python 3.10+. No third-party dependencies for the default demo.

```bash
python3 -m unittest discover -s tests -v
python3 -m logistics
```

The demo creates `output/demo.db` (SQLite) and a report bundle under `output/demo/`. Four CSVs provide CRM portfolio/activity, commercial ranking, parcel exceptions, and customer activity. Metadata records the cutoff and confirms synthetic provenance. Existing output folders cannot be overwritten. To run the same inputs again, use `python3 -m logistics --output output/rerun`; the database recognizes the same input fingerprint.

Optional Excel output:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[excel]'
python -m logistics --excel --output output/excel-demo
```

Optional PostgreSQL backend (requires Docker, and the `postgres` extra):

```bash
pip install -e '.[postgres]'
export DEMO_DB_PASSWORD='choose-a-local-demo-password'
docker compose up -d --wait db
export LOGISTICS_DATABASE="postgresql://demo:${DEMO_DB_PASSWORD}@localhost:55432/logistics_demo"
python -m logistics --output output/postgres-demo
```

Use a URL-safe local demo password or URL-encode it. PostgreSQL stores report rows as JSON text keyed by cutoff and row ID. This is a starter persistence adapter, not a production warehouse. The v0.2 PostgreSQL 16 demo was verified on Ubuntu: first publication, unchanged rerun, 342 analytical rows reconciled and Excel output validated. The v0.3 typed views were also verified on Ubuntu using the same synthetic demo database.

## Mock API and dashboard

```bash
python3 -m logistics --source mock-api --page-size 17 --output output/api-demo --database output/api-demo.db
```

The process starts a temporary HTTP service on an ephemeral loopback port, retrieves five paginated synthetic resources, validates page sequence and record counts, then shuts the service down. No external network service is contacted. Open `output/api-demo/dashboard.html` in a browser for the offline KPI dashboard. The HTML is also generated for local-fixture runs. Neither backend is a production ingestion connector.

## Demo preview

[Open the generated synthetic dashboard source](docs/demo/index.html) or download that HTML file and open it locally in a browser. The file is a static, self-contained preview (no external requests).

## Engineering features

- Stable identifiers, duplicate conflict detection and referential integrity checks.
- Current versus previous CRM snapshot comparison with distinct lead activity.
- Month-to-date sales, reporting-window counts, target attainment and team-based ranking.
- Parcel lifecycle reconstruction with deterministic latest event selection, explicit terminal exceptions and a 48-hour inactivity rule.
- Two-window customer activity comparison (not a prediction of churn or lifetime acquisition).
- Transactional database publication, immutable cutoff fingerprint and separately staged report bundle.
- Automated regression tests and GitHub Actions configuration.

## PostgreSQL BI views

After publication, run `python -m logistics.bi` with the demo PostgreSQL DSN in `LOGISTICS_DATABASE`. Eight typed views expose historical and latest snapshots. See [BI integration and DAX measures](docs/powerbi.md). All eight views were installed and the four latest-snapshot row counts were reconciled on PostgreSQL 16. The disposable PostgreSQL integration test also passed on Ubuntu. Remote CI validation remains pending.

## Scope and limitations

All data are fabricated. No real company APIs, credentials, customer records, source code, performance figures or BI binaries are included. The pipeline ingests local synthetic fixtures or a loopback-only paginated mock HTTP API. It never connects to a real CRM. CSV reports can be imported into Power BI; no native Power BI project is included. SQLite tests cover the default demo. A PostgreSQL integration test runs against a fresh disposable database when LOGISTICS_TEST_POSTGRES is set; a GitHub Actions service job is configured but has not yet run remotely. Database and filesystem publication are separate transactions, not one distributed atomic operation. A database commit can succeed before report directory publication; a rerun into a fresh output directory repairs that case. Snapshot comparisons are observed differences, not complete CRM audit trails. Reporting uses UTC midnight demo cutoffs.

See [local validation results](docs/validation.md) and [metric definitions](docs/metrics.md) for business rules. This is a new demonstration implementation, not a claim that these exact files were used in an internship. No third-party company materials should be added without explicit authorization and review.

No license is assigned by this draft. The repository owner should review the code and confirm publication/licensing rights before selecting a license or publishing.
