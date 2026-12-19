# Methods and limitations

## Current implemented model

Character TF-IDF features (2–5 character n-grams) feed class-weighted logistic regression. A stratified 60/10/30 train/calibration/test split is used. The classifier fits only the training partition; sigmoid (Platt) calibration fits only the isolated calibration partition; test metrics are calculated only on held-out test examples. Threshold 0.5 is used by the current UI. This initial training split is random, so repeated templates can cross partitions; leakage-aware evaluation is still required before research claims.

## Robustness

The Trick Lab includes deterministic functions for leetspeak, zero-width characters, homoglyphs, spacing, mixed script, hxxp disguise, emoji stuffing, and alternating case. The defense uses NFKC, zero-width removal, selected homoglyph replacements, hxxp restoration, and conservative single-letter spacing cleanup. Each technique is independently seeded. The defense is heuristic and may not recover every modification.

## Tactic indicators

Tactics are readable rules and are returned separately from the classifier score. They are investigative hints, not learned predictions and not proof of malicious intent.

## Language/domain limits

The selected Kaggle corpus is the Indian Telecom SMS Spam Collection (`junioralive/india-spam-sms-classification`), with an MIT license stated by its source repository. The audit found no Devanagari text. Roman-script messages are not language-annotated, so Hinglish coverage is unverified. The `spam` class combines unwanted spam and may not equal confirmed scam/fraud. The separate attached Kaggle notebook references the English UCI SMS Spam Collection; it is not the selected Indian dataset.

## Not yet implemented

Multilingual embeddings and the optional Hinglish transformer remain out of scope until language-labeled data is available. Word-level highlights aggregate positive linear feature contributions; this is a model attribution, not causal evidence. The template-aware evaluation and robustness experiments are available as explicit CLI runs and their results are persisted.
