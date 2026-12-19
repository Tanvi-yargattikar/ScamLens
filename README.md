# ScamLens
### Explainable AI-Powered Scam SMS Detection and Robustness Analysis

ScamLens is an AI-powered SMS scam detection platform designed to identify suspicious messages, explain the reasoning behind predictions, detect potentially malicious URLs, and evaluate model robustness against text obfuscation techniques.

Unlike conventional spam classifiers that provide only a binary prediction, ScamLens combines explainable machine learning, calibrated risk estimation, suspicious link analysis, and adversarial robustness testing to provide a more transparent approach to SMS threat detection.

---

## Application Preview

### Message Analysis

Analyze SMS messages and receive a risk score, classification, detection signals, word-level explanations, and suspicious URL warnings.

![ScamLens Message Analysis](docs/img/check.jpg)

### Robustness and Stress Testing

Evaluate the model against different text obfuscation techniques and compare baseline predictions with normalized predictions.

![ScamLens Stress Testing](docs/img/stress.jpg)

### Evidence and Explainability

Understand the evidence behind model predictions through word-level analysis and supporting detection signals.

![ScamLens Evidence Analysis](docs/img/evidence.jpg)

---

## Key Features

- **AI-Powered SMS Classification:** Detects spam and suspicious SMS messages using Character-level TF-IDF and Logistic Regression.
- **Explainable Predictions:** Identifies influential words using an occlusion-based explanation technique.
- **Calibrated Risk Estimation:** Uses Platt scaling to calibrate model probability estimates.
- **Suspicious URL Detection:** Identifies look-alike brands, URL shorteners, IP-based hosts, and non-HTTPS links using heuristic checks.
- **Adversarial Robustness Testing:** Evaluates model performance against eight text obfuscation attacks.
- **Text Normalization Defense:** Compares detection performance before and after text normalization.
- **Leakage-Aware Evaluation:** Compares random and template-grouped dataset splits.
- **Privacy-Aware Feedback:** Allows users to report incorrect predictions without storing message text.

---

## System Workflow

ScamLens follows a machine learning pipeline to analyze and evaluate suspicious SMS messages.

1. **Message Input:** The user submits an SMS message through the web interface.
2. **Text Preprocessing:** Input text is processed and converted into character-level TF-IDF features.
3. **Classification:** A Logistic Regression model predicts whether the message is spam or ham.
4. **Probability Calibration:** Platt scaling calibrates the model's probability estimates.
5. **Explainability:** Word-level occlusion analysis identifies influential parts of the message.
6. **URL Analysis:** Suspicious links are evaluated using heuristic detection rules.
7. **Robustness Evaluation:** The message can be tested against obfuscation attacks and normalization defenses.
8. **Result Visualization:** The application presents the prediction, estimated risk, and supporting evidence.

---

## Model Performance and Evaluation

**Dataset:** Indian Telecom SMS Spam Collection  
**Dataset Size:** 2,267 SMS messages  
**Random Seed:** 42

| Evaluation Metric | Result |
|---|---:|
| Random Split – F1 Score | 0.996 |
| Random Split – Recall | 0.991 |
| Template-Grouped Split – F1 Score | 0.987 |
| Template-Grouped Split – Recall | 0.975 |
| Recall Under Attack – Baseline | 0.983 |
| Recall Under Attack – Normalized | 0.991 |
| Median CPU Inference Time | ~1.2 ms |
| Model Size | 0.48 MB |

### Evaluation Methodology

The project evaluates the model using random and template-grouped data splits to investigate the influence of similar message templates across training and evaluation datasets.

Robustness experiments examine how text obfuscation affects classification and whether normalization improves detection performance.

**Evaluation Disclaimer:** These results are measured on the selected dataset distribution and do not establish real-world scam detection accuracy. High evaluation scores do not guarantee protection against financial fraud. All risk scores should be interpreted as model estimates rather than definitive judgments.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React 19, JavaScript, Vite |
| UI and Animation | CSS, Motion |
| Backend | Python, FastAPI, Pydantic |
| Database | SQLAlchemy |
| Machine Learning | Scikit-learn, Logistic Regression |
| Feature Extraction | Character-level TF-IDF |
| Data Processing | Pandas, NumPy |
| Testing | Pytest |
| Development and Deployment | Docker, GitHub Actions |

---

## Project Structure

```text
ScamLens/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── database.py
│       └── services/
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── ml/
│   ├── data/
│   ├── models/
│   ├── evaluation/
│   ├── experiments/
│   ├── preprocessing/
│   └── robustness/
│
├── artifacts/
│   ├── models/
│   └── results/
│
├── configs/
├── data/
│   └── raw/
│
├── docs/
│   ├── img/
│   │   ├── check.jpg
│   │   ├── stress.jpg
│   │   └── evidence.jpg
│   ├── API.md
│   ├── DATASETS.md
│   ├── EVALUATION.md
│   ├── METHODS.md
│   └── GLOSSARY.md
│
├── scripts/
├── tests/
│
├── requirements.txt
├── requirements-dev.txt
├── run.py
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.11 or Python 3.12
- Node.js 22 or later
- Git
- Internet connection for the initial dataset download

### 1. Clone the Repository

```bash
git clone https://github.com/Tanvi-yargattikar/ScamLens.git

cd ScamLens
```

### 2. Create a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Download the Dataset and Run the Application

```bash
python run.py
```

During the first run, the application downloads the public dataset from Kaggle and trains the machine learning model.

If Kaggle authentication or dataset consent is required, configure Kaggle credentials or manually place the downloaded CSV file at:

```text
data/raw/spam_ham_india.csv
```

### 4. Access the Application

After the application starts, open:

```text
http://localhost:8000
```

### 5. Run Using Docker

```bash
docker compose up --build
```

### 6. Run Frontend in Development Mode

```bash
cd frontend

npm ci

npm run dev
```

### 7. Execute Automated Tests

From the project root:

```bash
pip install -r requirements-dev.txt

python -m pytest -q
```

---

## API Documentation

ScamLens exposes REST API endpoints for message analysis, explainability, robustness testing, and feedback.

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | `/api/analyze` | Analyzes an SMS and returns a risk prediction |
| POST | `/api/explain` | Generates word-level explanations and URL checks |
| POST | `/api/lab` | Executes obfuscation and normalization experiments |
| POST | `/api/feedback` | Accepts feedback on incorrect predictions |
| GET | `/api/results/{name}` | Retrieves experiment reports |

For additional API specifications, refer to [API Documentation](docs/API.md).

---

## Research and Technical Contributions

ScamLens explores several important aspects of machine learning-based suspicious message detection:

- Character-level feature extraction for identifying manipulated text.
- Probability calibration for more meaningful risk estimation.
- Occlusion-based explainability for understanding model predictions.
- Template-aware evaluation to investigate potential data leakage.
- Adversarial text transformations to evaluate model robustness.
- Text normalization as a defense against common obfuscation techniques.
- Bootstrap confidence intervals for experimental comparisons.

Detailed methodology and evaluation information are available in the `docs/` directory.

---

## Limitations

- The model is trained on one public SMS dataset and may not generalize to all real-world scam messages.
- Evaluation metrics do not guarantee real-world detection performance.
- A hand-written rule lowers scores for routine debit and credit alerts without links or requests.
- The brand list used for suspicious URL detection is limited.
- User feedback is saved locally in `artifacts/feedback.jsonl` but is not currently used for model retraining.
- ScamLens is an assistive detection system and should not replace independent verification of suspicious messages.

---

## Dataset

**Indian Telecom SMS Spam Collection**

Source: [Kaggle – Indian Telecom SMS Spam Classification](https://www.kaggle.com/datasets/junioralive/india-spam-sms-classification)

The dataset is downloaded during the initial setup and is not included in this repository.

---

## Future Improvements

- Expand the training dataset with more diverse and recent scam-message patterns.
- Improve multilingual SMS classification.
- Expand suspicious URL and brand detection coverage.
- Evaluate model robustness using independent external datasets.
- Explore additional explainability techniques.
- Improve model monitoring and feedback-based evaluation.

---

## Author

**Tanvi Yargattikar**

Artificial Intelligence and Data Science Engineering Student

- GitHub: [Tanvi-yargattikar](https://github.com/Tanvi-yargattikar)
- Project: [ScamLens Repository](https://github.com/Tanvi-yargattikar/ScamLens)

---

## License

This project is licensed under the MIT License. Refer to the [LICENSE](LICENSE) file for additional information.

---

<p align="center">
  <b>ScamLens — Making suspicious messages easier to understand, evaluate, and investigate.</b>
</p>
