# Glossary

- **Ham:** Dataset label for a message annotated as legitimate.
- **Spam:** Unwanted or harmful message label. In this corpus, it is not separately annotated as fraud.
- **Character n-gram:** A short sequence of neighboring characters, such as `kyc` or `http`, used as a model feature.
- **TF-IDF:** A weighting method that emphasizes text fragments that are useful in a message relative to the corpus.
- **Calibration:** Adjusting model scores so that confidence better matches observed frequencies on held-out examples.
- **Brier score:** Mean squared error between predicted probability and binary outcome; lower is better.
- **Expected calibration error (ECE):** Weighted gap between average confidence and observed positive rate across score bins.
- **Template:** A message form after common variable fields such as URLs and numeric identifiers are masked.
- **Template leakage:** Near-matching templates appear in multiple data partitions, making evaluation less representative of unseen templates.
- **Precision:** Of messages flagged positive, the fraction labeled positive in the evaluation set.
- **Recall:** Of positive messages in the evaluation set, the fraction found by the model.
- **F1:** Harmonic mean of precision and recall.
- **PR-AUC:** Area under the precision-recall curve.
- **Perturbation:** A controlled text alteration used to measure classifier robustness.
- **Platt scaling:** A sigmoid calibration method fit on isolated calibration examples.
