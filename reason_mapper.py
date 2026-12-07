"""Maps a bank's hold or rejection message to one user action, or falls back to a human-written line.

Three banks word the same problem in three styles (codes, upper-case free text, sentences), so a keyword
table misses new wordings. Baseline: keyword rules. Model: character n-gram TF-IDF + logistic regression,
trained on data/bank_reasons.csv. Scored by exact match on 30 hand-written messages (data/reason_testset.csv)
phrased unlike the training data. Below THRESHOLD confidence the app shows FALLBACK instead of a guess."""
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA = Path(__file__).parent / "data"
THRESHOLD = 0.5  # set before looking at the test set; the prototype lets you move it

# What the applicant reads for each action: the problem, and the one thing they can do.
ACTIONS = {
    "name_mismatch": ("Your name doesn't match your PAN", "Edit your name"),
    "reupload_document": ("The bank couldn't read a document", "Upload the document again"),
    "redo_video_kyc": ("Your video KYC didn't go through", "Start video KYC again"),
    "credit_decline": ("The bank didn't approve this card", None),
    "other": ("The bank has paused your application", "Get help"),
}
FALLBACK = ("The bank has paused your application", "Get help")

RULES = [  # baseline: first matching keyword wins
    (r"name|surname", "name_mismatch"),
    (r"document|proof|upload|legible|readable|blur|copy|image", "reupload_document"),
    (r"video|vkyc|liveness|face", "redo_video_kyc"),
    (r"cibil|bureau|credit|score|policy|eligible|income|obligation", "credit_decline"),
]


def rule_predict(message: str) -> str:
    text = message.lower()
    return next((action for pattern, action in RULES if re.search(pattern, text)), "other")


def train():
    df = pd.read_csv(DATA / "bank_reasons.csv")
    model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), lowercase=True),
                          LogisticRegression(max_iter=2000, C=5))
    return model.fit(df["message"], df["action"])


def score(model=None, threshold: float = THRESHOLD) -> pd.DataFrame:
    """One row per test message: rule and model predictions, model confidence, and the result in the app."""
    model = model or train()
    test = pd.read_csv(DATA / "reason_testset.csv")
    proba = model.predict_proba(test["message"])
    test["rule"] = test["message"].map(rule_predict)
    test["model"] = model.classes_[proba.argmax(axis=1)]
    test["confidence"] = proba.max(axis=1).round(2)
    test["result"] = [
        "fallback" if conf < threshold else ("correct" if pred == want else "wrong")
        for pred, conf, want in zip(test["model"], test["confidence"], test["expected_action"])
    ]
    return test


def summary(scored: pd.DataFrame) -> dict:
    n = len(scored)
    return {
        "cases": n,
        "rule_exact_match_pct": round(float(100 * (scored["rule"] == scored["expected_action"]).mean()), 1),
        "model_exact_match_pct": round(float(100 * (scored["model"] == scored["expected_action"]).mean()), 1),
        **{f"{k}_at_threshold": int((scored["result"] == k).sum()) for k in ("correct", "fallback", "wrong")},
    }


if __name__ == "__main__":
    s = score()
    pd.set_option("display.width", 200)
    print(s.to_string(index=False))
    print(summary(s))
