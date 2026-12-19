"""Deterministic, seeded text transformations for a defensive robustness lab."""

from __future__ import annotations

import random
import re
import unicodedata

LEET = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "$", "t": "7"}
HOMO = {"a": "а", "e": "е", "o": "о", "c": "с", "p": "р"}  # visually similar Cyrillic forms
ZERO_WIDTH = "\u200b"
EMOJIS = ("🔒", "⚠️", "💸", "📩", "✅")
LEET_BACK = str.maketrans({"4": "a", "3": "e", "1": "i", "0": "o", "5": "s", "$": "s", "7": "t"})


def transform(text: str, technique: str, intensity: float = .3, seed: int = 42) -> tuple[str, dict[str, object]]:
    """Apply one of the eight supported obfuscations; intensity is in [0.1, 0.5]."""
    if not .1 <= intensity <= .5:
        raise ValueError("intensity must be between 0.1 and 0.5")
    rng = random.Random(seed)
    chars = list(text)
    eligible = [i for i, c in enumerate(chars) if c.isalpha()]
    count = min(len(eligible), max(1, round(len(eligible) * intensity))) if eligible else 0
    selected = set(rng.sample(eligible, count)) if count else set()
    edits = 0
    if technique in {"leetspeak", "homoglyphs", "mixed_script", "alternating_case"}:
        for i in sorted(selected):
            c = chars[i]
            low = c.lower()
            if technique == "leetspeak" and low in LEET:
                chars[i] = LEET[low]
                edits += 1
            elif technique in {"homoglyphs", "mixed_script"} and low in HOMO:
                chars[i] = HOMO[low] if c.islower() else HOMO[low].upper()
                edits += 1
            elif technique == "alternating_case":
                chars[i] = c.upper() if c.islower() else c.lower()
                edits += 1
        result = "".join(chars)
    elif technique == "zero_width":
        out = []
        for i, c in enumerate(text):
            out.append(c)
            if i in selected:
                out.append(ZERO_WIDTH)
                edits += 1
        result = "".join(out)
    elif technique == "spacing":
        result = re.sub(r"(?<=\w)(?=\w)", lambda _: " " if rng.random() < intensity else "", text)
        edits = result.count(" ") - text.count(" ")
    elif technique == "hxxp":
        result, edits = re.subn(r"(?i)https?://", lambda m: "hxxp://" if m.group().lower().startswith("http") else m.group(), text, count=1)
    elif technique == "emoji_stuffing":
        position = rng.randrange(len(text) + 1)
        result = text[:position] + rng.choice(EMOJIS) + text[position:]
        edits = 1
    else:
        raise ValueError(f"unsupported technique: {technique}")
    return result, {"technique": technique, "intensity": intensity, "seed": seed, "edits": edits}


def leetspeak(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "leetspeak", intensity, seed)


def zero_width(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "zero_width", intensity, seed)


def homoglyphs(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "homoglyphs", intensity, seed)


def spacing(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "spacing", intensity, seed)


def mixed_script(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "mixed_script", intensity, seed)


def hxxp(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "hxxp", intensity, seed)


def emoji_stuffing(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "emoji_stuffing", intensity, seed)


def alternating_case(text: str, intensity: float = .3, seed: int = 42):
    return transform(text, "alternating_case", intensity, seed)


def normalize_defense(text: str) -> str:
    """Conservatively reverse common obfuscations; deterministic and idempotent."""
    value = unicodedata.normalize("NFKC", text).replace(ZERO_WIDTH, "")
    value = value.translate(str.maketrans({v: k for k, v in HOMO.items()}))
    value = re.sub(r"(?i)hxxps?://", "https://", value)
    # Recover leetspeak only inside tokens that already contain letters.
    value = re.sub(r"\b(?=[\w$]*[A-Za-z])(?=[\w$]*[0-9$])[\w$]+\b", lambda m: m.group().translate(LEET_BACK), value)
    # Join isolated single-letter runs only; preserve normal word boundaries.
    value = re.sub(r"\b(?:[a-zA-Z]\s+){2,}[a-zA-Z]\b", lambda m: m.group().replace(" ", ""), value)
    value = re.sub(r"\s+", " ", value).strip()
    return value
