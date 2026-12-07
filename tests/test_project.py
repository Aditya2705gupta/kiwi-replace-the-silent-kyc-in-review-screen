import json
import os
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import analysis  # noqa: E402
import reason_mapper  # noqa: E402
from generate_dataset import generate  # noqa: E402
from helpers import load, queries, run  # noqa: E402

needs_neon = pytest.mark.skipif(not os.environ.get("DATABASE_URL") and not (ROOT / ".env").exists(),
                                reason="needs DATABASE_URL (Neon)")


def test_data_reproduces():
    assert generate().read_text() == generate().read_text()


def test_funnel_dates_are_in_order():
    apps = pd.read_csv(generate(), parse_dates=["applied_on", "vkyc_on", "review_ended_on", "activated_on"])
    assert (apps["vkyc_on"].dropna() >= apps.loc[apps["vkyc_on"].notna(), "applied_on"]).all()
    assert (apps["activated_on"] > pd.Timestamp("2026-12-07")).sum() == 0
    assert set(apps.loc[apps["activated_on"].notna(), "outcome"]) == {"approved"}
    assert apps.loc[apps["outcome"] == "in_review", "bank_message"].isna().all()


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


def test_sample_size_matches_textbook():
    assert analysis.sample_size_per_arm(0.5, 0.1) == 385


def test_mapper_never_shows_a_guess_below_threshold():
    generate()
    scored = reason_mapper.score()
    low = scored["confidence"] < reason_mapper.THRESHOLD
    assert (scored.loc[low, "result"] == "fallback").all()
    assert (scored.loc[~low, "result"] != "fallback").all()
    s = reason_mapper.summary(scored)
    assert s["cases"] == 40 and s["model_exact_match_pct"] >= s["rule_exact_match_pct"]


def test_unseen_hold_message_falls_back():
    # Scenario 3: a message unlike any training template gets the human-written line, not a guessed action.
    generate()
    scored = reason_mapper.score().set_index("message")
    assert scored.loc["OT97 Dedupe check in progress", "result"] == "fallback"


@needs_neon
def test_every_query_runs_on_neon():
    generate()
    load()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"


@needs_neon
def test_prototype_data_is_current():
    # Every number in the prototype comes from analysis.py; rerun it if this fails.
    generate()
    load()
    assert json.loads((ROOT / "app" / "tracker.json").read_text()) == json.loads(json.dumps(analysis.build()))
