# Phase 1 learning notes

## What was implemented

A dataset audit command reads labeled tabular data and reports aggregates without printing message contents. A conservative template normalizer masks common variable fields.

## Why

Before training, we need to understand class balance, duplicates, message lengths, script coverage, and repeated templates. These affect model evaluation and claims about language coverage.

## Files and decisions

- `ml/data/audit.py` loads the source file and produces aggregate metadata.
- `ml/preprocessing/templates.py` masks common variables for rough template grouping.
- `docs/DATASETS.md` records sources, licensing, and limitations.
- Name masking is omitted because guessed names could corrupt English or Hinglish. Script counts are coarse Unicode indicators, not language identification.

## Viva questions

1. **Why audit before training?** To find imbalance, duplicates, and coverage gaps that could make evaluation misleading.
2. **Why map ham to 0 and spam to 1?** It gives the model a consistent binary target; documenting it makes results interpretable.
3. **What is template leakage?** Similar message structures appear in train and test, making a model look better than it handles unseen templates.
4. **Why are names not masked yet?** Reliable detection is not established, and false masking could damage meaning.
5. **Does a good UCI score prove Indian scam detection works?** No. The corpus does not establish performance on Indian scam messages.
