-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Dates load as text from CSV, so they are cast with ::date. Snapshot date of the data: 2026-12-07.

-- name: funnel_by_bank
-- How many applications reach each stage, per issuing bank.
SELECT bank,
       COUNT(*)                                             AS applied,
       COUNT(vkyc_on)                                       AS video_kyc_done,
       COUNT(review_ended_on)                               AS bank_answered,
       COUNT(*) FILTER (WHERE outcome = 'approved')         AS approved,
       COUNT(activated_on)                                  AS activated,
       ROUND(100.0 * COUNT(activated_on) / COUNT(*), 1)     AS activated_pct
FROM applications
GROUP BY bank
ORDER BY applied DESC;

-- name: review_time_by_bank
-- Days from video KYC to the bank's first answer. p50-p90 is the "usually takes" range the tracker shows.
SELECT bank,
       COUNT(*)                                                                            AS answered,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY review_ended_on::date - vkyc_on::date) AS p50_days,
       PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY review_ended_on::date - vkyc_on::date) AS p90_days
FROM applications
WHERE review_ended_on IS NOT NULL
GROUP BY bank
ORDER BY p50_days;

-- name: stuck_in_review
-- Share of applications that sat in bank review more than 7 days, including ones still waiting today.
WITH reviewed AS (
  SELECT bank,
         COALESCE(review_ended_on::date, DATE '2026-12-07') - vkyc_on::date AS review_days
  FROM applications
  WHERE vkyc_on IS NOT NULL
)
SELECT COALESCE(bank, 'All banks')                                       AS bank,
       COUNT(*)                                                          AS reached_review,
       COUNT(*) FILTER (WHERE review_days > 7)                           AS over_7_days,
       ROUND(100.0 * COUNT(*) FILTER (WHERE review_days > 7) / COUNT(*), 1)  AS over_7_days_pct,
       COUNT(*) FILTER (WHERE review_days > 14)                          AS over_14_days
FROM reviewed
GROUP BY ROLLUP (bank)
ORDER BY GROUPING(bank) DESC, 1;

-- name: time_to_activation
-- Days from application to card activation, and the share activated within 14 days of applying.
SELECT COALESCE(bank, 'All banks')                                                        AS bank,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY activated_on::date - applied_on::date) AS median_days,
       COUNT(activated_on)                                                                AS activated,
       ROUND(100.0 * COUNT(*) FILTER (WHERE activated_on::date - applied_on::date <= 14)
             / COUNT(*), 1)                                                               AS activated_14d_pct
FROM applications
WHERE applied_on::date <= DATE '2026-12-07' - 14   -- only applications old enough to have had 14 days
GROUP BY ROLLUP (bank)
ORDER BY GROUPING(bank) DESC, 1;

-- name: holds_by_action
-- What the bank's holds ask for, how many applicants fixed them, and how fixed holds ended.
SELECT true_action                                                        AS action,
       COUNT(*)                                                           AS holds,
       COUNT(hold_fixed_on)                                               AS fixed,
       ROUND(100.0 * COUNT(hold_fixed_on) / COUNT(*), 1)                  AS fixed_pct,
       COUNT(*) FILTER (WHERE hold_fixed_on IS NOT NULL AND outcome = 'approved') AS approved_after_fix,
       COUNT(*) FILTER (WHERE outcome = 'hold')                           AS still_on_hold
FROM applications
WHERE first_answer = 'hold'
GROUP BY true_action
ORDER BY holds DESC;

-- name: support_by_wait
-- Support contacts per application by how long the bank took to answer.
WITH waits AS (
  SELECT COALESCE(review_ended_on::date, DATE '2026-12-07') - vkyc_on::date AS review_days, support_contacts
  FROM applications
  WHERE vkyc_on IS NOT NULL
)
SELECT CASE WHEN review_days <= 7 THEN '0-7 days'
            WHEN review_days <= 14 THEN '8-14 days'
            WHEN review_days <= 30 THEN '15-30 days'
            ELSE 'over 30 days' END                         AS wait,
       MIN(review_days)                                    AS sort_key,
       COUNT(*)                                            AS applications,
       SUM(support_contacts)                               AS contacts,
       ROUND(AVG(support_contacts), 2)                     AS contacts_per_application
FROM waits
GROUP BY 1
ORDER BY sort_key;

-- name: monthly_cohorts
-- 14-day activation rate by application month, and the change from the month before.
WITH cohorts AS (
  SELECT DATE_TRUNC('month', applied_on::date)::date AS month,
         COUNT(*) AS applied,
         ROUND(100.0 * COUNT(*) FILTER (WHERE activated_on::date - applied_on::date <= 14) / COUNT(*), 1)
           AS activated_14d_pct
  FROM applications
  WHERE applied_on::date <= DATE '2026-12-07' - 14
  GROUP BY 1
)
SELECT month, applied, activated_14d_pct,
       activated_14d_pct - LAG(activated_14d_pct) OVER (ORDER BY month) AS change_pts
FROM cohorts
ORDER BY month;
