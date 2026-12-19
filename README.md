# Tell card applicants what happens next while the bank reviews them

An independent project on **Kiwi**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by Kiwi.

**Live prototype:** https://kiwi-replace-the-silent-kyc-in-revi.vercel.app  |  **Deck:** [report/report.pdf](report/report.pdf)

> **Synthetic data.** The application funnel is generated to match public facts (three issuing banks, a stated
> 7–10 working-day review, user reports of month-long waits). Findings show the method, not Kiwi's real numbers.
> Review quotes and help-centre facts are real and linked.

## Problem

Kiwi doesn't issue cards itself: YES Bank, Punjab National Bank and AU Small Finance Bank underwrite them
([faayda.com](https://faayda.com/cards/kiwi-rupay)). After video KYC the applicant waits for the bank, and the
app's only tracking is one status on the home screen
([help centre](https://gokiwi.in/helpcenter/cardapplication/4c1/)). Kiwi says approval "usually takes 7 to 10
working days after Video KYC" ([help centre](https://gokiwi.in/helpcenter/cardapplication/4c2/)), but users
report 14 days to a month on "KYC in review". KYC and onboarding friction is about 4 of the ~20 recent reviews
readable on [AppTail](https://apptail.io/app/kiwi-rupay-credit-card-on-upi-iiSm/india) and
[AppBrain](https://www.appbrain.com/app/kiwi-rupay-upi-credit-card/in.gokiwi.kiwitpap).

Kiwi has said it issued 2 lakh+ cards against a 1-million-card target
([Business Standard](https://www.business-standard.com/companies/news/kiwi-cofounder-mohit-bedi-quits-cbo-role-moves-into-advisory-position-126041701144_1.html)),
so every applicant who stalls in this wait is a user Kiwi acquired but never activated.

## The customer

A first-time card applicant who has done everything asked of them and now waits on a decision they can't see
or influence. Their journey ([research/teardown.md](research/teardown.md)):

1. Sign up, enter PAN, fill a long form ("about 30 minutes").
2. Video KYC with a bank agent: 5–15 minutes, sometimes failing on network, GPS or a missing original PAN.
3. **The wait.** One status, "KYC in review". No day count, no usual range, no sign of whether anything is wrong.
4. If the bank holds the application, a WhatsApp message says to open the app and "review the details", without
   saying what is wrong.
5. Approved, rejected, or still waiting a month later.

Where it hurts is step 3. They can't tell a normal wait from a stuck one, so they ask support (the most frequent
complaint theme, ~6 of ~20 reviews) or give up:

> "I have been waiting for the approval from last 1 month, but till date its showing your KYC is in review."
> — [App Store review](https://apptail.io/app/kiwi-rupay-credit-card-on-upi-iiSm/india)

> "Even after having 730+ cibil couldn't get credit card. Simply time waste"
> — [Google Play review, 29 Apr 2026](https://www.appbrain.com/app/kiwi-rupay-upi-credit-card/in.gokiwi.kiwitpap)

One reviewer's profile showed only a first name with no way to edit it, and the PNB KYC agent cancelled the card
(RESEARCH.md). That is a fixable problem the applicant never got the chance to fix.

## Findings

From 6,000 synthetic applications, Jun–Nov 2026, snapshot 7 Dec 2026 (`sql/queries.sql` on Neon):

1. **43.8% of applications that reach the bank wait more than 7 days for an answer** (62.0% at PNB, 43.6% at
   AU, 34.1% at YES Bank). 501 waited more than 14 days.
2. **Median 12 days from applying to an active card**; 35.5% are active within 14 days of applying.
3. **Each bank moves at its own speed.** Median review is 6 days at YES Bank, 7 at AU and 9 at PNB; the 90th
   percentile is 12, 14 and 17.4 days. One "7–10 working days" line can't be right for all three.
4. **Holds are mostly fixable, and fewer than half get fixed.** 581 holds asked the applicant to fix a name,
   re-upload a document or redo video KYC; 45.1% were fixed, and 86.6% of those were then approved.
5. **Support contacts per applicant double after day 7** (0.19 at 0–7 days, 0.40 at 8–14, 0.91 at 15–30). This
   link is built into the synthetic data, so it shows the query, not a fact about Kiwi.

## Recommendation

**Replace the single "KYC in review" status with a four-stage tracker** (details submitted, video KYC done,
bank review, card issued). Owner: the onboarding PM, with the bank-partnerships team for the bank data.

- During bank review it shows the day count and the usual range at the applicant's own bank (p50 to p90 from
  the last 90 days), and turns amber with Get help past the 90th percentile.
- When the bank holds the application, it shows one plain-language problem and the one action that fixes it
  ("Your name doesn't match your PAN", **Edit your name**). The bank's message is mapped by a small classifier;
  below 0.5 confidence the app shows a human-written line and Get help instead of a guess.
- **Expected impact (estimate):** 17.9 extra active cards per 1,000 applications if the fix rate for holds rises
  from 45.1% to 70% (assumed), and 86.3 fewer support contacts per 1,000 if the tracker answers 30% of them
  (assumed), about 11.5 support hours at 8 minutes each (assumed).
- **How to test:** A/B, below.

## Product thinking

- **Why this first.** Cards issued is the number Kiwi's leadership talks about, and the bank-review wait is the
  longest step between an acquired user and an active card. Kiwi can't make the banks faster, but it can stop
  the wait being silent. That is the cheapest part of the funnel to fix: it needs data Kiwi already receives.
- **Success metric:** share of applicants with an active card within 14 days of applying (35.5% in the sample).
  Secondary: "where is my application?" support contacts per applicant.
- **Guardrails:** applications abandoned mid-KYC don't rise by more than 1 point, and no copy promises an
  approval or a date the bank hasn't given ("usually", never "will").
- **Smallest version to ship:** the bank-review stage only, for one bank first (the slowest, PNB in this sample),
  with the day count and usual range. Hold reasons come second, once real bank messages are labelled.
- **Trade-off:** showing a real rejection reason may push some rejected applicants to support or to a rival card
  instead of quietly drifting away. I'd accept that: the reviews show that silence already costs trust, and a
  clear "this decision is the bank's" line stops people waiting for something that won't come.
- **A/B plan:** half of new applicants who finish video KYC see the tracker. Detecting a 2-point lift on a 35.5%
  base needs **9,092 applicants per arm** (5% significance, 80% power); run until both arms reach that, then wait
  14 days for activations. Ship if 14-day activation rises significantly and the guardrails hold.
- **What to test next:** whether the "taking longer than usual" state plus Get help lowers or raises support
  contacts, and whether a WhatsApp message that names the fix (not just "review the details") lifts fix rates.

## The reason mapper (AI variant)

Three banks send hold reasons in three styles: YES Bank-style codes ("NM01 Name mismatch PAN vs application"),
PNB-style upper-case text ("CUSTOMER NAME NOT MATCHING WITH PAN"), and AU-style sentences. A keyword table breaks
when words collide ("Video KYC done but credit score below cutoff") or are missing ("Aadhaar scan too dark to
read"). `reason_mapper.py` trains a character n-gram TF-IDF + logistic regression model on 600 synthetic bank
messages and maps each to one of five actions.

Scored by exact match on 40 hand-written messages phrased unlike the training data (`data/reason_testset.csv`):

| | Exact match |
|---|---|
| Keyword rules (baseline) | 75.0% |
| Model | 90.0% |

In the app, at 0.5 confidence: **33 right action shown, 5 fallback, 2 wrong**. The two wrong ones: "Credit card
already issued to customer by bank - duplicate" read as a credit decline (the tracker never shows "declined" on
a hold, so the applicant sees the fallback), and "Selfie does not match PAN photograph" read as a name mismatch.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `funnel_by_bank` | Applications reaching each stage, per bank | 3 |
| `review_time_by_bank` | p50 and p90 days from video KYC to the bank's answer (the tracker's "usual" range) | 3 |
| `stuck_in_review` | Share in bank review over 7 and 14 days, per bank and overall (ROLLUP) | 4 |
| `time_to_activation` | Median days from applying to an active card; 14-day activation rate | 4 |
| `holds_by_action` | What holds ask for, how many got fixed, how fixed holds ended | 4 |
| `support_by_wait` | Support contacts per applicant by wait length | 4 |
| `monthly_cohorts` | 14-day activation by application month, change vs last month (LAG) | 6 |

## Walkthrough

The page opens on a Today/Fix flowchart and the **Customer view** (dark theme; a switch in the header turns it
light). **Guide me** walks the same steps one tap at a time.

1. The phone shows **With tracker** for a PNB applicant on day 0: "Day 0 of a usual 9–17 days". Tap
   **Move to day** to reach day 9, still inside the usual range.
2. Tap **Move to day 18**: past PNB's 90th percentile the badge turns amber, "Taking longer than usual", with
   Get help. Pick **YES Bank** above to start over with its 6–12 day range.
3. Tap **Bank answers**: the bank holds the application ("Only first name captured; agent unable to verify
   identity", confidence 0.61). The phone shows "Your name doesn't match your PAN" and **Edit your name**.
   Tap it, then **Bank answers** again: card issued.
4. Tap **Today's app** and step through the same wait: a spinner and "Your KYC is in review" every day, then a
   WhatsApp line that says to "review the details".
5. Flip the switch to the **Kiwi team view**: 43.8% of applications wait more than 7 days, the usual range and
   share over 7 days per bank, and the reason mapper. Pick a bank message or a threshold (0.3 to 0.8) and the
   right, fallback and wrong counts on the 40 test messages recompute. **Check the numbers** links to the SQL
   lines and CSV files.

## Tested with

The three scenarios from PLAN.md, each unlike the main data:

| Scenario | Input | Result |
|---|---|---|
| Fast bank, normal wait | YES Bank, day 3, still reviewing | Grey "With the bank", "Day 3 of a usual 6–12 days", no button |
| Wait past the usual range | PNB, day 25, still reviewing | Amber "Taking longer than usual", 17-day line, Get help |
| Unseen hold message | On hold, "OT97 Dedupe check in progress" (confidence 0.35) | Fallback line and Get help, never a guessed action (`tests/test_project.py`) |

`pytest` also checks that the data reproduces, funnel dates are in order, every query returns rows on Neon,
the sample-size formula matches the textbook case (385 per arm for 50% vs 60%), the mapper never shows a guess
below the threshold, and `app/tracker.json` matches a fresh run of `analysis.py`.

## How I used AI and how I checked it

Claude (an AI assistant) wrote the data generator, SQL, Python, model, prototype and deck from my brief and
Muse's research. I checked every number in this README and the deck against the query and script output, and
every company fact against a link in RESEARCH.md or the teardown. **One correction:** the first 30-message test
set scored 100% for both the keyword rules and the model, because it was written by someone who knew the
keywords. I added 10 messages where keywords collide or are missing; the 75% vs 90% gap comes from those. I
also changed the hold screen so it never shows "declined" from a text guess, after seeing the duplicate-card
message mapped to a credit decline.

## Decisions

- **Product track, no phone walk-through.** Aditya isn't eligible for a Kiwi card, so the journey is rebuilt
  from Kiwi's help centre and public reports. The "Today" screen is a reconstruction, labelled as one.
- **Synthetic data, per 1,000 applications.** Kiwi's application volume isn't public, so sizing is per 1,000
  applications instead of per month.
- **PNB is the slowest bank in the data.** It is the newest partner (Apr 2026); that is an assumption, not a
  public fact.
- **The model is trained locally, not an LLM.** The build has no internet, and a small classifier with a
  fallback is easier to check. The prototype shows saved predictions for the 40 test messages, not free text.
- **Threshold 0.5,** set before scoring. The prototype lets you move it.
- **The prototype is styled like Kiwi's app, and labelled as a concept.** It sits in a Kiwi-style app frame
  (Kiwi's green, the Sora typeface, rounded cards, pill buttons) so a reader sees the tracker where it would
  live in the application flow. Kiwi's name appears as plain text, not their logo, and a ribbon on the screen
  says it is a concept, not Kiwi's app, and not affiliated with Kiwi. No checked Kiwi logo file was available
  (`app/logo.png`), so the phone's top bar shows the name as text.
- **Customer view first, team view behind one switch.** The applicant's wait is stepped with buttons (Move to
  day, Bank answers) instead of sliders, so the guide and a first-time visitor can follow one button at a time.
  The bank, reason-mapper and threshold controls moved to the Kiwi team view.
- **Tableau view not built.** The product track doesn't need it; `tableau/dashboard_spec.md` describes the
  partnerships team's stuck-applications view for later.

## Limitations

- Synthetic data: volumes, review times, hold rates and fix rates are assumptions shaped to public facts. Real
  numbers will differ.
- The link between waiting and support contacts is built into the data, so the support saving is a method, not
  a measured effect.
- The mapper's training messages are synthetic templates; real bank messages will be messier, and the 40-case
  test set is small and written by the builder.
- The lift (45.1% to 70% of holds fixed, 30% of contacts avoided) is assumed. Only the A/B test can measure it.
- The current app screen wasn't observed directly; its wording comes from a review quote and Kiwi's help pages.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py && python helpers.py && python analysis.py   # data, SQL on Postgres, app/tracker.json
python -m pytest -q
```
