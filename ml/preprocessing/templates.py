"""Conservative template normalization used for approximate grouping."""

from __future__ import annotations

import re
import unicodedata

URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)\S+")
EMAIL_RE = re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")
AMOUNT_RE = re.compile(r"(?i)(?:₹|rs\.?\s*|inr\s*)?\b\d+(?:[,.]\d+)*(?:\s*(?:rupees?|rs\.?|inr))?\b")


def normalize_template(text: str) -> str:
    """Mask common variable fields; names are not guessed or altered."""
    value = unicodedata.normalize("NFKC", text).casefold()
    value = URL_RE.sub(" <url> ", value)
    value = EMAIL_RE.sub(" <email> ", value)
    value = PHONE_RE.sub(" <phone> ", value)
    value = AMOUNT_RE.sub(" <number> ", value)
    return re.sub(r"\s+", " ", value).strip()
