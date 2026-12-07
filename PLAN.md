# Plan

**Track:** product (PM lens). **Company:** Kiwi. **Master project** for the UPI credit-card cluster: the
issuing banks, the review quotes and the copy are the only Kiwi-specific parts (top of `generate_dataset.py`,
`app/tracker.json`, README and deck).

## Who uses it

- **The applicant** sees the tracker in the app between video KYC and card activation.
- **Inside Kiwi:** the onboarding PM (owns the screen and the A/B test) and the bank-partnerships team (uses
  the per-bank review times and hold reasons to chase slow banks).

## The one question

How many applicants sit in bank review longer than they were told, and what would a status tracker that
names the next step win back?

## Data model (synthetic, fixed seed, shaped to public facts)

- `applications`: one row per card application, Jun–Nov 2026, snapshot 7 Dec 2026. Bank (YES Bank, PNB,
  AU Small Finance Bank), applied date, video KYC date, review end, outcome (approved, rejected, hold,
  in review, dropped before KYC), hold reason (bank's raw text and true action), whether the hold was fixed,
  activation date, support contacts during the wait.
- `bank_reasons`: bank hold/reject messages in each bank's own style (codes, upper-case free text, sentences)
  with the user action they map to. Training data for the reason mapper.
- `reason_testset`: 30 hand-written bank messages, phrased unlike the training templates, with the expected
  action. Scores the mapper.

## Analysis

- **SQL** (`sql/queries.sql`): funnel by bank, review time p50/p90 by bank, share stuck in review > 7 days,
  days from application to activation, holds by action and how many got fixed, support contacts by wait
  length, monthly cohorts with 14-day activation.
- **Python** (`analysis.py`): sizing per 1,000 applications (recovered activations, support contacts saved,
  assumptions shown), A/B sample size for 14-day activation.
- **ML** (`reason_mapper.py`): keyword-rule baseline vs TF-IDF + logistic regression mapping bank messages to
  one of 5 user actions, with a confidence threshold below which a human-written fallback line is shown.

## Prototype screen

One screen: a phone mock of the application status, with a Before (today's silent "KYC in review") / After
(tracker) switch. Inputs on the left: bank, days since video KYC, bank status, the bank's message, and the
mapper's confidence threshold. The tracker recomputes: stage, "usually takes X–Y days at this bank" from the
SQL, an amber "taking longer than usual" state past p90, and for holds the one action to take (or the
fallback line when the mapper is unsure).

## Three test scenarios (differ from the main data)

1. **Fast bank, normal wait:** YES Bank, day 3 of review → blue "In bank review", no warning.
2. **Slow wait past the usual range:** PNB, day 25 of review → amber "Taking longer than usual", Get help shown.
3. **Unseen hold message:** AU, hold with a message the mapper has never seen and scores low → fallback line,
   never a guessed action. Plus the 30-case reason test set, scored by exact match.

## Headline number

Median days from application to card activation, and the share of applications stuck in bank review beyond
7 days (both from `sql/queries.sql` on Neon).
