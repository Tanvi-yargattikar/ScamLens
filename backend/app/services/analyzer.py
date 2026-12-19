"""Model-backed analysis and transparent tactic heuristics."""

from __future__ import annotations

import logging
import time
import unicodedata
from itertools import pairwise
from pathlib import Path

import joblib

from ml.robustness.transforms import normalize_defense

logger = logging.getLogger("scamlens.analysis")
MODEL_PATH = Path("artifacts/models/scamlens_char_model.joblib")
_model = None

TACTICS = {
    "urgency": (r"\b(urgent|immediately|now|today|within\s+\d+\s*(?:min|hour)|turant|abhi|jaldi)\b", "Creates time pressure."),
    "bank_impersonation": (r"\b(bank|account|card|sbi|hdfc|icici|axis|paytm|phonepe|gpay)\b", "Mentions a bank, account or payment service."),
    "otp_request": (r"\b(otp|one[- ]time password|verification code|share.*code)\b", "Mentions a one-time code."),
    "kyc_request": (r"\b(kyc|verify.*account|update.*(?:pan|aadhaar|aadhar))\b", "Requests identity or account verification."),
    "payment_request": (r"\b(pay|payment|transfer|upi|send\s+(?:₹|rs|inr)|collect request)\b", "Requests or refers to a payment."),
    "suspicious_link": (r"(?i)(https?://|www\.|hxxps?://|bit\.ly/|tinyurl\.com/)", "Contains a URL-like string."),
    "prize_claim": (r"\b(won|winner|prize|lottery|claim your|reward)\b", "Mentions a prize or reward claim."),
    "job_fee": (r"\b(job|work from home|registration fee|joining fee|application fee)\b", "Mentions a job or possible fee."),
    "government_impersonation": (r"\b(government|income tax|police|aadhaar|aadhar|pan card|ministry)\b", "Mentions a government service or identity document."),
}


def get_model():
    global _model
    if _model is None and MODEL_PATH.is_file():
        _model = joblib.load(MODEL_PATH)
    return _model


def tactics(text: str) -> list[dict[str, object]]:
    """Find transparent keyword indicators with exact character spans."""
    import re

    found = []
    for name, (pattern, explanation) in TACTICS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            found.append({"name": name, "explanation": explanation, "evidence": match.group(), "start": match.start(), "end": match.end()})
    return found


def obfuscation_findings(text: str) -> list[dict[str, object]]:
    """Identify visible manipulation clues independently of the classifier."""
    import re

    findings = []
    patterns = [
        ("zero_width", r"[\u200b-\u200f\u2060\ufeff]", "Invisible Unicode formatting character detected."),
        ("hxxp_disguise", r"(?i)hxxps?://", "URL scheme uses an hxxp disguise."),
        ("spaced_letters", r"(?<!\w)(?:[A-Za-z]\s+){2,}[A-Za-z](?!\w)", "Multiple single-letter tokens appear separated by spaces."),
        ("leet_like_token", r"\b(?=[A-Za-z0-9$]*[A-Za-z])(?=[A-Za-z0-9$]*[013457$])[A-Za-z][A-Za-z0-9$]{2,}\b", "A word contains digit or symbol substitutions."),
    ]
    for name, pattern, explanation in patterns:
        match = re.search(pattern, text)
        if match:
            findings.append({"name": name, "explanation": explanation, "evidence": match.group(), "start": match.start(), "end": match.end()})
    scripts = {}
    for i, char in enumerate(text):
        if char.isalpha():
            name = unicodedata.name(char, "")
            script = "latin" if "LATIN" in name else "cyrillic" if "CYRILLIC" in name else "greek" if "GREEK" in name else "other"
            scripts.setdefault(script, i)
    if "latin" in scripts and any(s in scripts for s in ("cyrillic", "greek")):
        pos = next(i for i, c in enumerate(text) if "CYRILLIC" in unicodedata.name(c, "") or "GREEK" in unicodedata.name(c, ""))
        findings.append({"name": "mixed_script", "explanation": "Latin and visually similar non-Latin letters are mixed.", "evidence": text[max(0, pos - 6):pos + 7], "start": max(0, pos - 6), "end": min(len(text), pos + 7)})
    letters = [(i, c) for i, c in enumerate(text) if c.isalpha()]
    # Count case switches inside words only; normal capitalised words are not a trick.
    flips = sum(a.islower() != b.islower() for (i, a), (j, b) in pairwise(letters) if j == i + 1)
    if len(letters) >= 8 and flips >= 5:
        findings.append({"name": "alternating_case", "explanation": "Letter casing switches unusually often across the message.", "evidence": text[letters[0][0]:letters[-1][0] + 1], "start": letters[0][0], "end": letters[-1][0] + 1})
    emojis = [(i, c) for i, c in enumerate(text) if unicodedata.category(c) == "So"]
    if len(emojis) >= 3:
        findings.append({"name": "emoji_stuffing", "explanation": "Several symbol or emoji characters appear in the message.", "evidence": "".join(c for _, c in emojis[:8]), "start": emojis[0][0], "end": emojis[-1][0] + 1})
    return findings


def is_routine_alert(text: str) -> bool:
    """A debit/credit notice with an amount that asks the reader to do nothing."""
    import re

    plain = normalize_defense(text).lower()
    notice = re.search(r"\b(debited|credited)\b", plain) and re.search(r"(₹|\brs\.?|\binr)\s*[\d,]+", plain)
    ask = re.search(r"https?|hxxp|www\.|\.(com|in|ly)\b|\d{10}|\b(click|call|verify|update|share|send|pay|reply|otp|kyc|pin|password|blocked|suspended|urgent|immediately|install|download|claim|whatsapp|contact)\b", plain)
    return bool(notice) and not ask and not obfuscation_findings(text)


def analyze(text: str, defense: bool = False) -> dict[str, object]:
    """Return an actual model prediction; error if no trained artifact exists."""
    model = get_model()
    if model is None:
        raise RuntimeError("No trained model found. Download a dataset and run python -m ml.models.train <file>.")
    normalized = normalize_defense(text) if defense else text
    started = time.perf_counter()
    predictor = model["calibrated"] if isinstance(model, dict) else model
    risk = float(predictor.predict_proba([normalized])[0, 1])
    latency = (time.perf_counter() - started) * 1000
    notice = "Risk is the model's calibrated score on its training domain, not a guarantee about real-world fraud."
    if is_routine_alert(text) and risk > .15:
        notice = f"Looks like a routine transaction alert with no link or request, so the model score of {risk:.0%} was lowered by a rule. If you did not make this payment, check with your bank."
        risk = .15
    verdict = "Likely Scam" if risk >= .75 else "Suspicious" if risk >= .4 else "Looks Fine"
    return {
        "risk": round(risk, 4), "verdict": verdict,
        "model": "Character TF-IDF + Logistic Regression (Platt calibrated)",
        "defense_applied": defense, "normalized_text": normalized,
        "tricks": obfuscation_findings(text), "tactics": tactics(text), "highlights": _linear_highlights(model, normalized),
        "latency_ms": round(latency, 2),
        "notice": notice,
    }


def _linear_highlights(artifact, text: str) -> list[dict[str, object]]:
    """Map positive character n-gram contributions to message word spans."""
    import re

    base = artifact.get("base") if isinstance(artifact, dict) else artifact
    if not hasattr(base, "named_steps"):
        return []
    vectorizer = base.named_steps.get("tfidf")
    classifier = base.named_steps.get("classifier")
    if vectorizer is None or classifier is None:
        return []
    matrix = vectorizer.transform([text])
    values = matrix.tocoo()
    contribution = [0.0] * len(text)
    features = vectorizer.get_feature_names_out()
    weights = classifier.coef_[0]
    lowered = text.lower()
    for feature_idx, tfidf_value in zip(values.col, values.data):
        term = features[feature_idx]
        score = float(weights[feature_idx] * tfidf_value)
        if score <= 0:
            continue
        start = lowered.find(term)
        while start >= 0:
            for pos in range(start, min(start + len(term), len(contribution))):
                contribution[pos] += score / max(len(term), 1)
            start = lowered.find(term, start + 1)
    spans = []
    for match in re.finditer(r"[^\W_]+(?:['’][^\W_]+)?", text, re.UNICODE):
        value = sum(contribution[match.start():match.end()])
        if value > 0:
            spans.append({"start": match.start(), "end": match.end(), "text": match.group(), "weight": round(value, 5)})
    return sorted(spans, key=lambda item: item["weight"], reverse=True)[:8]
