# Validation evidence

Local Ubuntu validation reported on December 7, 2026 (synthetic data only).

- v0.2: 14 regression tests passed; mock REST API ingestion succeeded.
- PostgreSQL 16: first publication `published`, identical sequential rerun `unchanged`; one batch, 6 CRM rows, 6 sales rows, 300 parcel rows and 30 customer rows.
- Excel workbook: four sheets reconciled to those row counts.
- v0.3: 14 regression tests passed, one disposable PostgreSQL test skipped. Eight typed BI views installed; four latest-snapshot row counts reconciled.
- Synthetic CRM totals: portfolio 60, created 3, maintained 14, converted portfolio 10. Commercial totals: 300 month-to-date pickups, target 600 (50% attainment).

The optional disposable PostgreSQL test must be run on a fresh database. A native Power BI report and the optional read-only BI login have not been verified.

v0.3.1 adds the validation record and an offline dashboard preview; analytical code and SQL are unchanged.

## Final local release validation

- v0.3.1: all 15 automated tests passed, including PostgreSQL integration against a fresh disposable database.
- Existing demonstration database preserved.
- Git repository initialized with 23 source and documentation files.
- Remote GitHub Actions: all three jobs passed (Python 3.10, Python 3.12 and PostgreSQL 16). [Initial workflow run](https://github.com/AbdellahKah/logistics-data-engineering-platform/actions/runs/47818761724).
- GitHub Pages: deployment built from `main` / `docs`; the [synthetic dashboard](https://abdellahkah.github.io/logistics-data-engineering-platform/demo/) returned HTTP 200 on December 7, 2026.
