-- Analytical projection of synthetic report snapshots. Run after initial publication.
CREATE SCHEMA IF NOT EXISTS bi;
CREATE OR REPLACE VIEW bi.crm AS
SELECT cutoff::timestamptz AS cutoff, payload::jsonb->>'owner_id' AS owner_id,
       (payload::jsonb->>'portfolio')::integer AS portfolio,
       (payload::jsonb->>'created')::integer AS created,
       (payload::jsonb->>'maintained')::integer AS maintained,
       (payload::jsonb->>'converted')::integer AS converted
FROM public.report_crm;
CREATE OR REPLACE VIEW bi.sales AS
SELECT cutoff::timestamptz AS cutoff, payload::jsonb->>'owner_id' AS owner_id,
       payload::jsonb->>'team' AS team,
       (payload::jsonb->>'period_pickups')::integer AS period_pickups,
       (payload::jsonb->>'mtd_pickups')::integer AS mtd_pickups,
       (payload::jsonb->>'target')::integer AS target,
       (payload::jsonb->>'attainment')::numeric AS attainment
FROM public.report_sales;
CREATE OR REPLACE VIEW bi.parcels AS
SELECT cutoff::timestamptz AS cutoff, payload::jsonb->>'parcel_id' AS parcel_id,
       payload::jsonb->>'customer_id' AS customer_id,
       payload::jsonb->>'status' AS status,
       (payload::jsonb->>'last_scan')::timestamptz AS last_scan,
       (payload::jsonb->>'inactive_hours')::numeric AS inactive_hours,
       payload::jsonb->>'exception' AS exception
FROM public.report_parcels;
CREATE OR REPLACE VIEW bi.customers AS
SELECT cutoff::timestamptz AS cutoff, payload::jsonb->>'customer_id' AS customer_id,
       (payload::jsonb->>'prior_pickups')::integer AS prior_pickups,
       (payload::jsonb->>'current_pickups')::integer AS current_pickups,
       payload::jsonb->>'activity' AS activity
FROM public.report_customers;
-- Use latest snapshot views by default, to avoid double-counting across cutoffs.
CREATE OR REPLACE VIEW bi.latest_crm AS SELECT * FROM bi.crm WHERE cutoff = (SELECT max(cutoff::timestamptz) FROM public.batches);
CREATE OR REPLACE VIEW bi.latest_sales AS SELECT * FROM bi.sales WHERE cutoff = (SELECT max(cutoff::timestamptz) FROM public.batches);
CREATE OR REPLACE VIEW bi.latest_parcels AS SELECT * FROM bi.parcels WHERE cutoff = (SELECT max(cutoff::timestamptz) FROM public.batches);
CREATE OR REPLACE VIEW bi.latest_customers AS SELECT * FROM bi.customers WHERE cutoff = (SELECT max(cutoff::timestamptz) FROM public.batches);
