"""SYNTHETIC card-application funnel for a UPI credit-card app. Fixed seed, so it reproduces exactly.

Shaped to public facts (RESEARCH.md):
- Cards are issued by three partner banks: YES Bank, Punjab National Bank and AU Small Finance Bank
  (https://faayda.com/cards/kiwi-rupay). PNB joined in Apr 2026, so it is modelled as the slowest reviewer.
- After video KYC, approval "usually takes 7 to 10 working days ... can take longer"
  (https://gokiwi.in/helpcenter/cardapplication/4c2/); users report a month "in review"
  (https://apptail.io/app/kiwi-rupay-credit-card-on-upi-iiSm/india).
- Holds come from a name that doesn't match PAN, unreadable documents and failed video KYC
  (research/teardown.md, RESEARCH.md review themes).
Everything else (volumes, rates, delays) is an assumption, set in BANKS and the constants below.
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
DATA = Path(__file__).parent / "data"
SNAPSHOT = date(2026, 12, 7)
START = date(2026, 6, 1)
APPLICATIONS = 6000

# Company-specific: swap these for another issuer's partner banks. share = share of applications,
# review_median = median calendar days from video KYC to the bank's first answer.
BANKS = {
    "YES Bank": {"share": 0.45, "review_median": 6},
    "AU Small Finance Bank": {"share": 0.30, "review_median": 7},
    "Punjab National Bank": {"share": 0.25, "review_median": 9},
}
DROP_BEFORE_KYC = 0.14          # leave before finishing video KYC
FIRST_ANSWER = {"approved": 0.68, "rejected": 0.18, "hold": 0.14}
HOLD_ACTION = {"name_mismatch": 0.35, "reupload_document": 0.30, "redo_video_kyc": 0.20, "other": 0.15}
FIX_RATE_TODAY = 0.45           # share of fixable holds the applicant fixes when the status is silent
APPROVED_AFTER_FIX = 0.85
ACTIVATE = 0.88                 # approved applicants who make the first payment

# Bank messages in each bank's own style. Code-like for YES, upper-case free text for PNB, sentences for AU.
MESSAGES = {
    "YES Bank": {
        "name_mismatch": ["NM01 Name mismatch PAN vs application", "NM02 - Applicant name not as per PAN",
                          "NM03 Surname missing in application"],
        "reupload_document": ["DOC03 Address proof not legible", "DOC05 - Document unclear, re-upload required",
                              "DOC07 PAN image cropped"],
        "redo_video_kyc": ["VK11 VKYC incomplete - call dropped", "VK12 - Liveness check failed",
                           "VK14 Location not captured during VKYC"],
        "credit_decline": ["CR21 - Bureau score below policy", "CR22 Declined as per internal credit policy",
                           "CR25 High existing obligations"],
        "other": ["OT99 - Referred for manual review", "OT98 Duplicate application check"],
    },
    "Punjab National Bank": {
        "name_mismatch": ["CUSTOMER NAME NOT MATCHING WITH PAN", "NAME AS PER PAN DIFFERS",
                          "ONLY FIRST NAME AVAILABLE KYC NOT POSSIBLE"],
        "reupload_document": ["DOCUMENT NOT CLEAR PLS RESUBMIT", "ADDRESS PROOF BLURRED",
                              "PAN COPY NOT READABLE"],
        "redo_video_kyc": ["VKYC NOT COMPLETED", "FACE NOT VISIBLE IN VIDEO", "VKYC CALL DISCONNECTED"],
        "credit_decline": ["CIBIL SCORE LOW", "NOT ELIGIBLE AS PER BANK POLICY", "INCOME CRITERIA NOT MET"],
        "other": ["PENDING WITH BRANCH", "UNDER VERIFICATION"],
    },
    "AU Small Finance Bank": {
        "name_mismatch": ["Applicant name differs from KYC records", "Name on application does not match PAN",
                          "Middle name mismatch with PAN"],
        "reupload_document": ["Uploaded document is unreadable", "Please share a clearer copy of address proof",
                              "Document image is blurred"],
        "redo_video_kyc": ["Video KYC could not be completed", "Customer face not clear on video call",
                           "Video KYC session expired"],
        "credit_decline": ["Credit bureau check not satisfied", "Application does not meet credit policy",
                           "Low credit score"],
        "other": ["Application under internal review", "Awaiting operations confirmation"],
    },
}
PREFIXES = ["", "", "Remarks: ", "Status HOLD | ", "Reason - ", "BANK_REMARK: "]
SUFFIXES = ["", "", " Ref {n}", " ({n})", ". Case {n}"]

# 40 hand-written messages, phrased unlike the templates above, to score the reason mapper (exact match).
TESTSET = [
    ("Applicant's middle name missing compared to PAN card", "name_mismatch"),
    ("Only first name captured; agent unable to verify identity", "name_mismatch"),
    ("NAME MISMATCH - PAN SHOWS FULL NAME", "name_mismatch"),
    ("NM04 Spelling of name differs from PAN", "name_mismatch"),
    ("Father's name entered in place of applicant name", "name_mismatch"),
    ("Name not matching as per Aadhaar", "name_mismatch"),
    ("PAN copy is cropped, share full image", "reupload_document"),
    ("DOC09 Photo of document too dark", "reupload_document"),
    ("ADDRESS PROOF EXPIRED PLS UPLOAD NEW", "reupload_document"),
    ("Address proof image is not readable", "reupload_document"),
    ("Signature on document not visible", "reupload_document"),
    ("Please re-upload a clear PAN photo", "reupload_document"),
    ("Video call disconnected before completion", "redo_video_kyc"),
    ("VK15 Customer not in India at time of VKYC", "redo_video_kyc"),
    ("ORIGINAL PAN NOT SHOWN ON VIDEO", "redo_video_kyc"),
    ("Liveness failed during video verification", "redo_video_kyc"),
    ("Poor network, video KYC incomplete", "redo_video_kyc"),
    ("Customer's face was not visible during the VKYC", "redo_video_kyc"),
    ("CIBIL BELOW CUTOFF", "credit_decline"),
    ("CR29 Multiple recent bureau enquiries", "credit_decline"),
    ("Thin credit file, declined as per policy", "credit_decline"),
    ("Existing overdue observed in bureau", "credit_decline"),
    ("Declined: does not meet the bank's credit policy", "credit_decline"),
    ("Low credit score, application not approved", "credit_decline"),
    ("Case parked, awaiting ops confirmation", "other"),
    ("OT97 Dedupe check in progress", "other"),
    ("PENDING FOR BRANCH SIGN OFF", "other"),
    ("Referred to the risk team for manual review", "other"),
    ("Existing customer of bank, card mapping pending", "other"),
    ("Application kept under verification", "other"),
    # Added after the first 30 scored 100% for both rule and model: wordings where keywords collide or are absent.
    ("Credit card already issued to customer by bank - duplicate", "other"),
    ("Name and photo on PAN not clear in uploaded copy", "reupload_document"),
    ("Original PAN not shown on call, name verified", "redo_video_kyc"),
    ("Agent could not hear the customer, session closed", "redo_video_kyc"),
    ("DPD 90+ in last 12 months", "credit_decline"),
    ("Selfie does not match PAN photograph", "redo_video_kyc"),
    ("Video KYC done but credit score below cutoff", "credit_decline"),
    ("Policy check pending at bank, no action needed", "other"),
    ("Mismatch between application and PAN records", "name_mismatch"),
    ("Aadhaar scan too dark to read", "reupload_document"),
]


def _pick(rng, weights: dict) -> str:
    return rng.choices(list(weights), weights=list(weights.values()))[0]


def _message(rng, bank: str, action: str) -> str:
    text = rng.choice(MESSAGES[bank][action])
    return rng.choice(PREFIXES) + text + rng.choice(SUFFIXES).format(n=rng.randrange(10000, 99999))


def _poisson(rng, lam: float) -> int:
    k, p, limit = 0, rng.random(), math.exp(-lam)
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def _applications(rng) -> list[list]:
    rows = []
    for i in range(1, APPLICATIONS + 1):
        bank = _pick(rng, {b: v["share"] for b, v in BANKS.items()})
        applied = START + timedelta(days=rng.randrange((date(2026, 11, 30) - START).days + 1))
        row = {"application_id": i, "bank": bank, "applied_on": applied, "vkyc_on": None, "review_ended_on": None,
               "first_answer": None, "bank_message": None, "true_action": None, "hold_fixed_on": None,
               "outcome": "dropped_before_kyc", "decided_on": None, "activated_on": None, "support_contacts": 0}
        if rng.random() < DROP_BEFORE_KYC:
            rows.append(row)
            continue
        vkyc = applied + timedelta(days=rng.choice([0, 0, 1, 1, 2, 3, 5]))
        ended = vkyc + timedelta(days=max(2, round(rng.lognormvariate(math.log(BANKS[bank]["review_median"]), 0.55))))
        row["vkyc_on"] = vkyc
        answer = _pick(rng, FIRST_ANSWER)
        decided, outcome, fixed = ended, answer, None
        if answer == "rejected":
            row["true_action"] = "credit_decline"
        elif answer == "hold":
            action = _pick(rng, HOLD_ACTION)
            row["true_action"] = action
            if action == "other":  # the bank clears it on its own, later
                decided = ended + timedelta(days=rng.randint(7, 20))
                outcome = "approved" if rng.random() < 0.7 else "rejected"
            elif rng.random() < FIX_RATE_TODAY:
                fixed = ended + timedelta(days=rng.randint(2, 12))
                decided = fixed + timedelta(days=rng.randint(3, 6))
                outcome = "approved" if rng.random() < APPROVED_AFTER_FIX else "rejected"
            else:
                decided, outcome = None, "hold"
        if row["true_action"]:
            row["bank_message"] = _message(rng, bank, row["true_action"])
        if ended > SNAPSHOT:  # the bank hasn't answered yet
            row.update(outcome="in_review", true_action=None, bank_message=None)
            waited = (SNAPSHOT - vkyc).days
        else:
            row.update(review_ended_on=ended, first_answer=answer)
            if fixed and fixed > SNAPSHOT:
                fixed, decided, outcome = None, None, "hold"
            if decided and decided > SNAPSHOT:  # only holds end after the first answer
                decided, outcome = None, "hold"
            row.update(hold_fixed_on=fixed, decided_on=decided, outcome=outcome)
            if outcome == "approved":
                act = decided + timedelta(days=rng.randint(0, 6))
                if rng.random() < ACTIVATE and act <= SNAPSHOT:
                    row["activated_on"] = act
            waited = (ended - vkyc).days
        # "Where is my application?" contacts grow once the wait passes a week; open holds add more.
        lam = 0.15 + 0.06 * max(0, waited - 7) + (0.5 if row["outcome"] == "hold" else 0)
        row["support_contacts"] = _poisson(rng, lam)
        rows.append(row)
    return rows


def _write(name: str, header: list[str], rows: list) -> Path:
    path = DATA / f"{name}.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def generate() -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    apps = _applications(rng)
    out = _write("applications", list(apps[0]), [list(r.values()) for r in apps])
    # Training data for the reason mapper: 40 messages per bank and action, in that bank's style.
    train = [(bank, _message(rng, bank, action), action)
             for bank in MESSAGES for action in MESSAGES[bank] for _ in range(40)]
    _write("bank_reasons", ["bank", "message", "action"], train)
    _write("reason_testset", ["message", "expected_action"], TESTSET)
    return out


if __name__ == "__main__":
    print(f"wrote {generate()}")
