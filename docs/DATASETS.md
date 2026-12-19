# Dataset investigation — Phase 1

## Selected dataset: Indian Telecom SMS Spam Collection (Kaggle)

- Kaggle dataset: [junioralive/india-spam-sms-classification](https://www.kaggle.com/datasets/junioralive/india-spam-sms-classification)
- Source repository: [junioralive/india-spam-sms-classification](https://github.com/junioralive/india-spam-sms-classification), which identifies fields `Msg` and `Label` (`ham`/`spam`) and states MIT licensing.
- Downloaded locally using KaggleHub. The raw CSV is in `data/raw/` and excluded from Git.
- Actual audit of the downloaded version: 2,267 rows; 1,522 ham and 745 spam; 204 exact duplicate rows; 2,063 unique message strings; 1,999 approximate templates; 80 repeated template groups. Script heuristics found no Devanagari rows. Roman-script language composition was not independently annotated, so Hinglish coverage is unverified.
- The binary spam/ham labels do not distinguish scams from marketing spam. Treat “scam” predictions as model flags for the combined spam class, not verified fraud labels. Report the dataset's collection method and limitations in any presentation.
- The training script records 2,267 recognized rows. The local dataset audit is generated in `artifacts/results/dataset_audit.json` and contains aggregates only.

## UCI SMS Spam Collection

- Source: [UCI Machine Learning Repository dataset 228](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
- UCI lists Creative Commons Attribution 4.0 International (CC BY 4.0).
- The commonly distributed file uses `ham` and `spam`; this project maps `ham` to 0 (legitimate) and `spam` to 1 (scam/spam).
- Its English-language SMS corpus is useful for an initial baseline but does not establish performance on current Indian UPI, KYC, OTP, or Hinglish scam messages. Inspect source provenance, language, duplicates, and templates after acquisition.
- No local copy was present or downloaded during Phase 1. Thus there are no measured record counts, class counts, duplicate counts, or model results.

## Attached Kaggle notebook

The user-provided `sms-spam-collection-dataset.ipynb` reads `./../input/spam.csv`, drops `Unnamed: 2` through `Unnamed: 4`, and renames columns `v1` and `v2` to category and text. It uses English NLTK stopwords and an English stemmer. This is the English SMS Spam Collection, not an Indian/Hinglish dataset. The notebook contains no embedded CSV, and no `spam.csv` was present in the workspace. The notebook itself does not provide dataset license metadata. Kaggle's [dataset listing](https://www.kaggle.com/uciml/sms-spam-collection-dataset) describes the corpus as 5,574 English SMS, with labels ham/spam, but reports the Kaggle copy license as Unknown. The [UCI upstream record](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) reports CC BY 4.0; prefer the upstream terms and attribution if licensing clarity is needed. Do not make Indian language/domain performance claims from this dataset.

## IIIT-D SMS Spam Dataset

- Source: [India Data for NLP dataset record](https://india-data.org/dataset-details/171770c1-3e73-4c3f-B757-7357f1f22cd0)
- The catalog describes a 2025 V1.0 release with 1,000 spam and 1,000 ham messages and a dataset user agreement. Review and accept the applicable terms before use. This project does not fetch it.
- The catalog description is not a full provenance or language audit. Verify these from the dataset documentation and actual data before making coverage claims.

## Audit policy

The audit command supports label-first TSV or CSV and recognizes `ham`/`legitimate`/`legit` as 0 and `spam`/`scam` as 1. Unknown labels are skipped; verify the source schema and mapping before accepting results. Reports contain aggregate statistics only; raw data is excluded by `.gitignore`.

The template normalizer masks URLs, email addresses, phone-like digit strings, and numerical/amount expressions. It does not mask names because dependable name detection is not established. Template groups are approximate; inspect possible false merges before drawing research conclusions.
