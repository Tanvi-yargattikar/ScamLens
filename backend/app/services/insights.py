"""Word-level explanations, offline link checks and anonymous feedback."""
import json
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

from backend.app.services.analyzer import analyze

OFFICIAL = {"sbi": "onlinesbi.sbi", "hdfc": "hdfcbank.com", "icici": "icicibank.com", "paytm": "paytm.com", "amazon": "amazon.in", "indiapost": "indiapost.gov.in"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "is.gd"}


def word_impact(text: str) -> list[dict]:
    """Occlusion: how much does the risk fall when one word is removed?"""
    base = float(analyze(text)["risk"])
    words = text.split()
    out = []
    for i, word in enumerate(words[:60]):
        rest = " ".join(words[:i] + words[i + 1:]) or "."
        out.append({"word": word, "impact": round(base - float(analyze(rest)["risk"]), 4)})
    return out


def inspect_links(text: str) -> list[dict]:
    found = []
    for raw in re.findall(r"(?:h(?:tt|xx)ps?://|www\.)[^\s<>\"]+", text, re.I):
        url = re.sub(r"^hxxp", "http", raw.rstrip(".,)!"), flags=re.I)
        try:
            host = (urlsplit(url if "://" in url else "http://" + url).hostname or "").lower()
        except ValueError:
            host = ""
        flags = []
        if url.lower().startswith("http://"):
            flags.append("Not encrypted (http)")
        if re.fullmatch(r"[\d.]+", host):
            flags.append("Uses a raw IP address")
        if host in SHORTENERS:
            flags.append("Shortened link hides the destination")
        if "xn--" in host or not host.isascii():
            flags.append("Look-alike characters in the domain")
        for brand, real in OFFICIAL.items():
            if brand in host.replace("-", "") and host != real and not host.endswith("." + real):
                flags.append(f"Mentions {brand} but is not {real}")
        found.append({"host": host or "unreadable", "flags": flags})
    return found


def save_feedback(correct_label: str, note: str) -> None:
    path = Path("artifacts/feedback.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"time": int(time.time()), "label": correct_label, "note": note}) + "\n")
