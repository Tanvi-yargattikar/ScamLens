"""Audit a labeled SMS TSV/CSV without writing message contents to the report."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import unicodedata
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

from ml.preprocessing.templates import normalize_template

LABEL_MAP = {"ham": 0, "legitimate": 0, "legit": 0, "spam": 1, "scam": 1}


def read_rows(path: Path, delimiter: str) -> list[tuple[str, str]]:
    """Read label-first rows and preserve delimiters occurring in TSV messages."""
    rows: list[tuple[str, str]] = []
    if delimiter == ",":
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames:
                columns = {name.strip().casefold(): name for name in reader.fieldnames if name}
                label_col = next((columns[k] for k in ("label", "category", "v1", "class") if k in columns), None)
                text_col = next((columns[k] for k in ("msg", "message", "text", "sms", "v2") if k in columns), None)
                if label_col and text_col:
                    for row in reader:
                        label = str(row.get(label_col, "")).strip().casefold()
                        message = str(row.get(text_col, "")).strip()
                        if label in LABEL_MAP and message:
                            rows.append((message, label))
                    return rows
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as source:
        for row in csv.reader(source, delimiter=delimiter):
            if len(row) < 2:
                continue
            label = row[0].strip().casefold()
            message = (delimiter.join(row[1:]) if delimiter == "\t" else row[1]).strip()
            if label in LABEL_MAP and message:
                rows.append((message, label))
    return rows


def script_counts(messages: Iterable[str]) -> dict[str, int]:
    """Count rows containing broad Unicode script indicators, not language labels."""
    result: Counter[str] = Counter()
    for message in messages:
        letters = [c for c in message if c.isalpha()]
        has_latin = any("LATIN" in unicodedata.name(c, "") for c in letters)
        has_devanagari = any(0x0900 <= ord(c) <= 0x097F for c in letters)
        has_other = any(0x0900 > ord(c) or ord(c) > 0x097F for c in letters if "LATIN" not in unicodedata.name(c, ""))
        if has_latin:
            result["latin"] += 1
        if has_devanagari:
            result["devanagari"] += 1
        if has_other:
            result["other_alphabetic"] += 1
        if not letters:
            result["no_letters"] += 1
    return dict(result)


def audit(rows: list[tuple[str, str]]) -> dict[str, object]:
    """Return aggregate facts only; never include input message content."""
    messages = [message for message, _ in rows]
    labels = Counter(LABEL_MAP[label] for _, label in rows)
    lengths = [len(message) for message in messages]
    templates = Counter(normalize_template(message) for message in messages)
    return {
        "records": len(rows),
        "label_mapping": LABEL_MAP,
        "class_counts": {"legitimate": labels[0], "scam_or_spam": labels[1]},
        "exact_duplicate_rows": len(messages) - len(set(messages)),
        "unique_messages": len(set(messages)),
        "message_length_characters": {
            "min": min(lengths) if lengths else None,
            "median": statistics.median(lengths) if lengths else None,
            "max": max(lengths) if lengths else None,
        },
        "script_row_counts": script_counts(messages),
        "template_groups": len(templates),
        "rows_in_repeated_templates": sum(n for n in templates.values() if n > 1),
        "repeated_template_group_count": sum(n > 1 for n in templates.values()),
        "privacy": "Message contents are excluded from this report.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Label-first input file")
    parser.add_argument("--format", choices=("tsv", "csv"), default="tsv")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"dataset file does not exist: {args.input}")
    report = audit(read_rows(args.input, "\t" if args.format == "tsv" else ","))
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
