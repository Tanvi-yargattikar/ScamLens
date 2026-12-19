# ScamLens 🔍

### Explainable AI-Powered Scam SMS Detection & Robustness Analysis

ScamLens is an AI-powered SMS scam detection platform that analyzes suspicious messages, explains why they are flagged, identifies potentially malicious links, and tests whether text obfuscation techniques can bypass the detection model.

Unlike traditional spam classifiers that only provide a prediction, ScamLens focuses on **explainability, calibrated risk estimation, and robustness testing**.

---

## 📸 Application Preview

### 1. Message Analysis

Analyze SMS messages and receive a risk score, classification, detection signals, word-level explanations, and suspicious link warnings.



### 2. Robustness & Stress Testing

Test the model against different message obfuscation techniques and compare baseline predictions with normalized predictions.



### 3. Evidence & Explainability

Explore the evidence behind model predictions and understand the signals contributing to the classification.



---

## ✨ Key Features

- **AI-Powered SMS Classification:** Detects spam and suspicious SMS messages using Character-level TF-IDF and Logistic Regression.
- **Explainable Predictions:** Identifies influential words using an occlusion-based explanation method.
- **Calibrated Risk Scores:** Uses Platt probability calibration to produce more reliable model probability estimates.
- **Suspicious Link Detection:** Checks for look-alike brands, URL shorteners, IP-based hosts, and non-HTTPS links.
- **Adversarial Stress Testing:** Evaluates model robustness against eight text obfuscation attacks.
- **Text Normalization Defense:** Tests whether normalization techniques improve detection under obfuscation.
- **Model Evaluation:** Compares random and template-grouped data splits.
- **Privacy-Aware Feedback:** Allows users to report incorrect predictions without storing message text.

---

## 🧠 How It Works

ScamLens follows a machine learning pipeline:

1. **Input:** User submits an SMS message.
2. **Preprocessing:** The message is processed and converted into character-level TF-IDF features.
3. **Classification:** A Logistic Regression model predicts whether the message is spam or ham.
4. **Calibration:** Platt scaling calibrates the model's probability estimates.
5. **Explainability:** Word-level occlusion analysis identifies influential text.
6. **URL Analysis:** Suspicious links are checked using heuristic rules.
7. **Robustness Testing:** The message can be evaluated against obfuscation attacks and normalization defenses.
8. **Output:** The interface displays the classification, estimated risk, and supporting evidence.

---

## 📊 Model Performance & Evaluation

**Dataset:** Indian Telecom SMS Spam Collection
**Dataset size:** 2,267 SMS messages
**Random seed:** 42

| Experiment                        |   Result |
| --------------------------------- | -------: |
| Random split – F1 Score           |    0.996 |
| Random split – Recall             |    0.991 |
| Template-grouped split – F1 Score |    0.987 |
| Template-grouped split – Recall   |    0.975 |
| Recall under attack – Baseline    |    0.983 |
| Recall under attack – Normalized  |    0.991 |
| Median CPU inference time         | \~1.2 ms |
| Model size                        |  0.48 MB |

### Evaluation Approach

ScamLens evaluates performance using both random and template-grouped splits to investigate the effect of similar message templates appearing across training and evaluation data.

It also evaluates robustness against text obfuscation and compares model behavior before and after normalization.

**Important:** These metrics are measured on the distribution of the selected dataset. They do not establish real-world scam detection accuracy or guarantee protection against financial fraud. Predictions are model estimates, not definitive judgments.

---

## 🛠️ Technology Stack

| Category                 | Technologies                      |
| ------------------------ | --------------------------------- |
| Frontend                 | React 19, JavaScript, Vite        |
| UI & Animation           | CSS, Motion                       |
| Backend                  | Python, FastAPI, Pydantic         |
| Database                 | SQLAlchemy                        |
| Machine Learning         | Scikit-learn, Logistic Regression |
| NLP & Feature Extraction | Character-level TF-IDF            |
| Data Processing          | Pandas, NumPy                     |
| Testing                  | Pytest                            |
| Deployment & Development | Docker, GitHub Actions            |

---

## 📂 Project Structure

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
├── docs/
│   ├── img/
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

## 🚀 Installation & Setup

### Prerequisites

- Python 3.11 or 3.12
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

### 3. Download Dataset & Run the Application

```bash
python run.py
```

On the first run, ScamLens downloads the public dataset from Kaggle and trains the model.

If Kaggle authentication or dataset consent is required, configure Kaggle access or manually place the dataset at:

```text
data/raw/spam_ham_india.csv
```

### 4. Open the Application

Once the application starts, open:

```text
http://localhost:8000
```

### 5. Run with Docker

If Docker is installed:

```bash
docker compose up --build
```

### 6. Frontend Development Mode

```bash
cd frontend

npm ci

npm run dev
```

### 7. Run Tests

From the project root:

```bash
pip install -r requirements-dev.txt

python -m pytest -q
```

---

## 🔌 API Endpoints

| Method | Endpoint              | Description                                      |
| ------ | --------------------- | ------------------------------------------------ |
| POST   | `/api/analyze`        | Analyze SMS and return risk prediction           |
| POST   | `/api/explain`        | Generate word-level explanations and link checks |
| POST   | `/api/lab`            | Run obfuscation and normalization tests          |
| POST   | `/api/feedback`       | Submit incorrect prediction feedback             |
| GET    | `/api/results/{name}` | Retrieve experiment reports                      |

For detailed API information, refer to [`docs/API.md`](docs/API.md).

---

## 🔬 Research & Evaluation

ScamLens explores several aspects of reliable text classification:

- Character-level feature extraction for detecting manipulated text.
- Probability calibration for more meaningful risk estimates.
- Word-level occlusion for prediction explainability.
- Template-aware evaluation to investigate data leakage.
- Adversarial text transformations and normalization defenses.
- Bootstrap confidence intervals for evaluation comparisons.

Additional experiment details are available in the `docs/` and `artifacts/results/` directories.

---

## ⚠️ Limitations

- The model is trained on one public SMS dataset and may not generalize to all real-world scam messages.
- High evaluation scores do not guarantee real-world detection performance.
- A hand-written rule lowers scores for routine debit/credit alerts without links or requests.
- The brand list used for suspicious link detection is limited.
- User feedback is saved locally in `artifacts/feedback.jsonl` but is not currently used for model retraining.
- ScamLens is an assistive detection tool and should not replace independent verification of suspicious messages.

---

## 📚 Dataset

**Indian Telecom SMS Spam Collection**

Source: [Kaggle – Junioralive](https://www.kaggle.com/datasets/junioralive/india-spam-sms-classification)

The dataset is downloaded during initial setup and is not included in this repository.

---

## 🔮 Future Improvements

- Expand training data with more diverse and recent scam-message patterns.
- Improve multilingual SMS detection.
- Expand suspicious URL and brand detection coverage.
- Evaluate robustness on external datasets.
- Explore additional explainability techniques.
- Improve model monitoring and feedback-based evaluation.

---

## 👩‍💻 Author

**Tanvi Yargattikar**

Artificial Intelligence & Data Science Engineering Student

- GitHub: [@Tanvi-yargattikar](https://github.com/Tanvi-yargattikar)
- Project Repository: [ScamLens](https://github.com/Tanvi-yargattikar/ScamLens)

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

\<p align="center">   \<b>ScamLens — Making suspicious messages easier to understand, evaluate, and investigate.\</b> \</p>
