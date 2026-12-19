import json
from pathlib import Path

import pytest

from backend.app.services.analyzer import obfuscation_findings
from ml.data.audit import audit, read_rows
from ml.models import train as train_module
from ml.preprocessing.templates import normalize_template
from ml.robustness.transforms import normalize_defense, transform


def test_template_normalization_masks_identifiers_and_is_stable():
    first = normalize_template("Pay Rs 500 at https://example.test/abc or call +91 98765 43210")
    assert "example.test" not in first
    assert "98765" not in first
    assert normalize_template(first) == first


def test_audit_report_never_contains_message_text(tmp_path: Path):
    marker = "PRIVATE_USER_MESSAGE_9381"
    source = tmp_path / "sms.tsv"
    source.write_text(f"ham\t{marker}\nspam\tWin now\n", encoding="utf-8")
    report = audit(read_rows(source, "\t"))
    assert report["records"] == 2
    assert report["class_counts"] == {"legitimate": 1, "scam_or_spam": 1}
    assert marker not in json.dumps(report)


def test_indian_kaggle_msg_label_csv_parser_preserves_commas(tmp_path: Path):
    source = tmp_path / "indian.csv"
    rows = ['Msg,Label', '"Payment received, thank you",ham', '"Verify KYC, link now",spam']
    rows.extend(f'"Routine message, number {i}",{"ham" if i % 2 else "spam"}' for i in range(18))
    source.write_text("\n".join(rows), encoding="utf-8")
    texts, labels = train_module.read_dataset(source)
    assert texts[:2] == ["Payment received, thank you", "Verify KYC, link now"]
    assert labels[:2] == [0, 1]
    assert len(texts) == 20


@pytest.mark.parametrize("technique", ["leetspeak", "zero_width", "homoglyphs", "spacing", "mixed_script", "hxxp", "emoji_stuffing", "alternating_case"])
def test_transformations_are_deterministic(technique):
    text = "URGENT verify your account at https://example.com today"
    left = transform(text, technique, .3, 17)
    right = transform(text, technique, .3, 17)
    assert left == right
    assert left[1]["seed"] == 17


def test_defense_is_idempotent_and_restores_common_hxxp():
    normalized = normalize_defense("hxxps://example.test\u200b")
    assert normalized.startswith("https://")
    assert "\u200b" not in normalized
    assert normalize_defense(normalized) == normalized


def test_obfuscation_clues_are_returned_separately():
    names = {finding["name"] for finding in obfuscation_findings("hxxps://ex.test\u200b pay p4ypal")}
    assert {"hxxp_disguise", "zero_width", "leet_like_token"}.issubset(names)


def test_invalid_intensity_rejected():
    with pytest.raises(ValueError):
        transform("hello", "leetspeak", .9, 3)


def test_training_saves_calibrated_artifact_and_metadata(tmp_path: Path, monkeypatch):
    from backend.app import database

    monkeypatch.setattr(database, "record_experiment", lambda *args, **kwargs: "test-run")
    source = tmp_path / "spam.csv"
    rows = ["v1,v2,Unnamed: 2,Unnamed: 3,Unnamed: 4"]
    for i in range(60):
        if i % 2:
            rows.append(f'ham,"Meeting at the office later number {i}",,,')
        else:
            rows.append(f'spam,"Claim your prize now number {i}",,,')
    source.write_text("\n".join(rows), encoding="utf-8")
    report = train_module.train(source, tmp_path / "artifacts", seed=13)
    assert report["split_sizes"] == {"train": 36, "calibration": 6, "test": 18}
    assert (tmp_path / "artifacts" / "scamlens_char_model.joblib").is_file()
    assert (tmp_path / "artifacts" / "metrics.json").is_file()


def test_api_validates_requests_and_does_not_log_text(monkeypatch, caplog):
    from fastapi import HTTPException
    from pydantic import ValidationError

    from backend.app.database import recent_experiments
    from backend.app.main import AnalyzeRequest, analyze_message
    from backend.app.services import analyzer

    marker = "PRIVATE_API_TEXT_55102"
    monkeypatch.setattr(analyzer, "get_model", lambda: None)
    with pytest.raises(ValidationError):
        AnalyzeRequest(text="x" * 1001)
    with caplog.at_level("INFO"), pytest.raises(HTTPException) as response:
        analyze_message(AnalyzeRequest(text=marker))
    assert response.value.status_code == 503
    assert marker not in caplog.text
    assert marker not in json.dumps(recent_experiments())


def test_routine_alert_rule():
    from backend.app.services.analyzer import is_routine_alert

    assert is_routine_alert("Your account has been debited with ₹450 for your recent purchase.")
    assert not is_routine_alert("Rs 450 debited. If not you, click http://bank.example")
    assert not is_routine_alert("INR 999 credited. Share OTP to confirm")


def test_explain_and_feedback_endpoints(monkeypatch):
    from fastapi.testclient import TestClient

    from backend.app.main import app

    monkeypatch.setattr("backend.app.main.save_feedback", lambda *args: None)
    client = TestClient(app)
    out = client.post("/api/explain", json={"text": "Verify at hxxp://sbi-kyc.example now"}).json()
    assert out["words"] and out["links"][0]["flags"]
    assert client.post("/api/feedback", json={"correct_label": "scam", "note": "x"}).json() == {"saved": True}
    assert client.post("/api/feedback", json={"correct_label": "bad"}).status_code == 422
