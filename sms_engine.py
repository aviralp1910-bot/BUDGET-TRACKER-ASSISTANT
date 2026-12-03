"""
=============================================================================
FinSight: "SMS One" Inference & Indian Bank/UPI SMS Parser Engine
=============================================================================
Parses incoming SMS / UPI notification text (GPay, PhonePe, Paytm, HDFC, SBI,
ICICI, Axis, Swiggy, Zomato, Blinkit, Tapri notes), filters out OTPs / credits /
spam, extracts exact INR amount, merchant, and payment mode, and predicts the
expense Category using the trained TF-IDF + LogisticRegression model.
=============================================================================
"""

import json
import os
import re
import socket
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
SMS_MODEL_PATH = os.path.join(MODELS_DIR, "sms_model.joblib")
SMS_METRICS_PATH = os.path.join(MODELS_DIR, "sms_metrics.json")

_sms_bundle = None
_sms_metrics = {}

OTP_KEYWORDS = (
    "otp",
    "one time password",
    "verification code",
    "do not share",
    "never share",
    "mpin",
    "cvv",
)

CREDIT_KEYWORDS = (
    "credited",
    "deposited",
    "received rs",
    "received inr",
    "received ₹",
    "cashback credited",
    "refund credited",
    "salary credited",
)

EXPENSE_TRIGGERS = (
    "debited",
    "spent",
    "paid",
    "sent",
    "withdrawn",
    "purchase",
    "txn of",
    "dr ",
    "upi",
    "vpa",
    "gpay",
    "google pay",
    "phonepe",
    "paytm",
    "swiggy",
    "zomato",
    "blinkit",
    "zepto",
    "uber",
    "ola",
    "rapido",
    "netflix",
    "spotify",
    "amazon",
    "flipkart",
)

PROMO_SPAM_KEYWORDS = (
    "pre-approved",
    "apply now",
    "win rs",
    "flat 50%",
    "loan approved",
    "kyc pending",
    "click here",
    "congratulations",
)

SUBCATEGORY_RULES = [
    (("swiggy", "zomato", "eatsure", "magicpin"), "Online Delivery"),
    (("chai", "tapri", "samosa", "tea", "poha", "pan", "canteen"), "Tapri & Snacks"),
    (("dominos", "pizza", "burger", "mcdonald", "kfc", "cafe", "starbucks", "chaayos", "biryani"), "Dining Out"),
    (("milk", "dairy", "amul", "bread"), "Milk & Dairy"),
    (("blinkit", "zepto", "instamart", "bigbasket", "grofers"), "Quick Commerce"),
    (("dmart", "kirana", "supermart", "reliance smart"), "Kirana"),
    (("uber", "ola", "auto", "cab", "taxi"), "Cab / Auto"),
    (("rapido", "metro", "dmrc", "irctc", "train", "bus", "petrol", "fuel", "hpcl", "iocl"), "Commute / Transit"),
    (("netflix", "spotify", "prime", "hotstar", "youtube", "sony liv"), "OTT Subscription"),
    (("jio", "airtel", "vi ", "vodafone", "bsnl", "recharge", "broadband", "wifi", "fibernet"), "Mobile & WiFi"),
    (("apollo", "medplus", "1mg", "pharmeasy", "netmeds", "pharmacy", "medicine", "clinic", "hospital"), "Medicine"),
    (("myntra", "ajio", "zudio", "zara", "pantaloons", "trends"), "Clothing"),
    (("groww", "zerodha", "mutual fund", "sip", "ppf", "lic"), "SIP / Investment"),
]


def load_sms_model():
    """Load trained SMS One TF-IDF + LogisticRegression bundle and metrics."""
    global _sms_bundle, _sms_metrics
    if _sms_bundle is None and os.path.exists(SMS_MODEL_PATH):
        try:
            _sms_bundle = joblib.load(SMS_MODEL_PATH)
        except Exception as e:
            print(f"Warning: Could not load SMS One model: {e}")
            _sms_bundle = None
    if not _sms_metrics and os.path.exists(SMS_METRICS_PATH):
        try:
            with open(SMS_METRICS_PATH, "r", encoding="utf-8") as f:
                _sms_metrics = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load SMS metrics: {e}")
            _sms_metrics = {}
    return _sms_bundle, _sms_metrics


def get_local_lan_ip() -> str:
    """Detect local LAN IP so the user can connect their phone over the same Wi-Fi."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def extract_amount(text: str):
    """Extract numeric INR transaction amount from Indian Bank / UPI SMS."""
    # Strip account numbers / card suffixes so XX4821 doesn't match
    cleaned = re.sub(r"(?:a/c|acct|account|card|xx+|x{2,})[\s:\-*]*\d{2,}", " ", text, flags=re.IGNORECASE)
    patterns = [
        r"(?:rs\.?|inr|₹)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)",
        r"(?:debited\s+by|debited\s+for|paid|spent|sent|amount\s+of|amt)\s*(?:rs\.?|inr|₹)?\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)",
    ]
    for pat in patterns:
        match = re.search(pat, cleaned, flags=re.IGNORECASE)
        if match:
            try:
                val = float(match.group(1).replace(",", ""))
                if 0 < val < 5_000_000:
                    return round(val, 2)
            except ValueError:
                continue
    return None


def extract_mode(text: str) -> str:
    """Infer payment channel from SMS keywords."""
    low = text.lower()
    if "gpay" in low or "google pay" in low:
        return "GPay (UPI)"
    if "phonepe" in low:
        return "PhonePe (UPI)"
    if "paytm" in low:
        return "Paytm (UPI)"
    if "credit card" in low or "cc " in low:
        return "Credit Card"
    if "debit card" in low or "atm" in low:
        return "Debit Card"
    if "upi" in low or "vpa" in low or "@" in low:
        return "UPI"
    if "netbanking" in low or "imps" in low or "neft" in low:
        return "Net Banking"
    if "cash" in low or "tapri" in low:
        return "Cash"
    return "UPI / Bank"


def extract_merchant(text: str) -> str:
    """Extract merchant or payee name from common Indian Bank / UPI SMS formats."""
    patterns = [
        r"(?:to\s+vpa\s+[\w.\-]+@[\w]+)\s*\(([^)]+)\)",
        r"(?:trf\s+to|transfer\s+to|paid\s+to|sent\s+to|towards|to)\s+([A-Za-z0-9 &._\-]{2,40}?)(?:\s+(?:on|via|ref|upi|from|at|bal|avl|not|for)\b|[.,;]|$)",
        r"(?:at)\s+([A-Za-z0-9 &._\-]{2,35}?)(?:\s+(?:on|via|ref|upi|from|bal|avl|not)\b|[.,;]|$)",
        r"info\s*:\s*upi/([^/\s,;]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            candidate = m.group(1).strip(" .:-")
            if candidate and not candidate.lower().startswith(("a/c", "xx", "account")):
                return candidate.title()
    return ""


def infer_subcategory(text: str) -> str:
    """Infer crisp sub-category from merchant/note tokens."""
    low = text.lower()
    for keys, sub in SUBCATEGORY_RULES:
        if any(k in low for k in keys):
            return sub
    return "General"


def predict_category(text: str) -> tuple[str, float, list]:
    """Run trained SMS One TF-IDF + LogisticRegression model on parsed text."""
    bundle, _ = load_sms_model()
    if bundle is None:
        return "Other", 50.0, []

    pipe = bundle["pipeline"]
    probs = pipe.predict_proba([text])[0]
    classes = bundle["classes"]
    ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
    top_cat, top_prob = ranked[0]
    alternatives = [{"category": c, "confidence": round(float(p) * 100, 1)} for c, p in ranked[:3]]
    return str(top_cat), round(float(top_prob) * 100, 1), alternatives


def parse_sms_and_classify(sms_text: str, sender: str = "", allow_plain_note: bool = False) -> dict:
    """
    Full SMS One pipeline:
    1. Filter OTP / credit / promo spam
    2. Extract Amount, Merchant, Payment Mode
    3. Predict Category + Confidence % with trained ML pipeline
    """
    text = (sms_text or "").strip()
    if not text:
        return {"is_expense": False, "reason": "Empty message."}

    low = text.lower()

    # Reject OTP / security codes immediately
    if any(k in low for k in OTP_KEYWORDS):
        return {"is_expense": False, "reason": "Filtered out: OTP / security verification message."}

    has_debit_trigger = any(k in low for k in EXPENSE_TRIGGERS)
    has_credit = any(k in low for k in CREDIT_KEYWORDS)

    # Reject income / credits / refunds unless also an explicit debit
    if has_credit and "debited" not in low and "paid" not in low and "spent" not in low:
        return {"is_expense": False, "reason": "Filtered out: Credit / Refund / Income alert (not an expense)."}

    # Reject promotional spam
    if any(k in low for k in PROMO_SPAM_KEYWORDS) and not has_debit_trigger:
        return {"is_expense": False, "reason": "Filtered out: Promotional / spam SMS."}

    if not allow_plain_note and not has_debit_trigger:
        return {"is_expense": False, "reason": "No debit / UPI expense pattern detected."}

    amount = extract_amount(text)
    if amount is None:
        return {"is_expense": False, "reason": "Could not extract a valid INR amount."}

    merchant = extract_merchant(text)
    mode = extract_mode(text)
    subcategory = infer_subcategory(f"{merchant} {text}")
    # Strip generic banking boilerplate so ML focuses on merchant + meaningful spend words
    semantic_text = re.sub(
        r"\b(?:rs\.?|inr|debited|paid|spent|sent|your|a/c|acct|account|from|to|via|on|ref|bal|avl|towards|for)\b",
        " ",
        text,
        flags=re.IGNORECASE,
    )
    query_for_ml = f"{merchant} {merchant} {subcategory} {semantic_text}".strip()
    category, confidence, top_3 = predict_category(query_for_ml)
    note_clean = merchant if merchant else text[:60]

    return {
        "is_expense": True,
        "amount": amount,
        "category": category,
        "subcategory": subcategory,
        "confidence": confidence,
        "top_predictions": top_3,
        "mode": mode,
        "merchant": merchant or "Detected Merchant",
        "note": note_clean,
        "sender": sender or "Device SMS",
        "raw_sms": text,
    }
