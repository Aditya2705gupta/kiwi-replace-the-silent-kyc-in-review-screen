"""Headline numbers, sizing and the A/B sample size, from the SQL on Neon. Writes app/tracker.json, the only
data the prototype reads, so every number on screen comes from this script.

Run after `python helpers.py` (which loads the CSVs): `python analysis.py`."""
import json
from pathlib import Path
from statistics import NormalDist

import reason_mapper
from helpers import run

OUT = Path(__file__).parent / "app" / "tracker.json"

# Assumptions (not in the data). Change them here; README and the deck show them next to each estimate.
FIX_RATE_WITH_TRACKER = 0.70     # fixable holds fixed when the app names the problem and the one action
CONTACTS_AVOIDED = 0.30          # share of "where is my application?" contacts the tracker answers
MINUTES_PER_CONTACT = 8
MDE_POINTS = 2.0                 # smallest lift in 14-day activation worth detecting, percentage points


def sample_size_per_arm(p0: float, lift: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Two-sided test of two proportions."""
    z = NormalDist().inv_cdf(1 - alpha / 2) + NormalDist().inv_cdf(power)
    p1 = p0 + lift
    return int(z ** 2 * (p0 * (1 - p0) + p1 * (1 - p1)) / lift ** 2) + 1


def build() -> dict:
    funnel = run("funnel_by_bank")
    review = run("review_time_by_bank")
    stuck = run("stuck_in_review").set_index("bank")
    activation = run("time_to_activation").set_index("bank")
    holds = run("holds_by_action").set_index("action")
    support = run("support_by_wait")

    applied = int(funnel["applied"].sum())
    per_k = 1000 / applied
    fixable = holds.drop(index="other")
    fix_rate_today = fixable["fixed"].sum() / fixable["holds"].sum()
    approve_after_fix = fixable["approved_after_fix"].sum() / fixable["fixed"].sum()
    activate_rate = funnel["activated"].sum() / funnel["approved"].sum()
    extra_fixes = fixable["holds"].sum() * (FIX_RATE_WITH_TRACKER - fix_rate_today)
    recovered = extra_fixes * approve_after_fix * activate_rate * per_k
    contacts = support["contacts"].sum() * per_k
    p0 = activation.loc["All banks", "activated_14d_pct"] / 100

    scored = reason_mapper.score()
    return {
        "headline": {
            "median_days_to_activation": float(activation.loc["All banks", "median_days"]),
            "over_7_days_in_review_pct": float(stuck.loc["All banks", "over_7_days_pct"]),
            "over_7_days_in_review_pct_by_bank": {b: float(stuck.loc[b, "over_7_days_pct"])
                                                  for b in stuck.index if b != "All banks"},
            "activated_14d_pct": float(activation.loc["All banks", "activated_14d_pct"]),
            "applications": applied,
        },
        "review_days": {r.bank: {"p50": float(r.p50_days), "p90": round(float(r.p90_days), 1)} for r in review.itertuples()},
        "sizing_per_1000_applications": {
            "fixable_holds": round(float(fixable["holds"].sum() * per_k), 1),
            "fix_rate_today_pct": round(float(100 * fix_rate_today), 1),
            "fix_rate_with_tracker_pct (assumed)": 100 * FIX_RATE_WITH_TRACKER,
            "approved_after_fix_pct": round(float(100 * approve_after_fix), 1),
            "activation_after_approval_pct": round(float(100 * activate_rate), 1),
            "recovered_activations": round(float(recovered), 1),
            "support_contacts_today": round(float(contacts), 1),
            "contacts_avoided (assumed 30%)": round(float(contacts * CONTACTS_AVOIDED), 1),
            "support_hours_saved (8 min each, assumed)":
                round(float(contacts * CONTACTS_AVOIDED * MINUTES_PER_CONTACT / 60), 1),
        },
        "ab_test": {
            "baseline_activated_14d_pct": round(100 * float(p0), 1),
            "mde_points": MDE_POINTS,
            "applicants_per_arm": sample_size_per_arm(float(p0), MDE_POINTS / 100),
        },
        "mapper": {
            "threshold": reason_mapper.THRESHOLD,
            "summary": reason_mapper.summary(scored),
            "actions": {k: {"problem": p, "button": b} for k, (p, b) in reason_mapper.ACTIONS.items()},
            "fallback": {"problem": reason_mapper.FALLBACK[0], "button": reason_mapper.FALLBACK[1]},
            "cases": scored[["message", "expected_action", "model", "confidence"]].to_dict("records"),
        },
    }


if __name__ == "__main__":
    result = build()
    OUT.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "mapper"}, indent=1))
    print(json.dumps(result["mapper"]["summary"]))
