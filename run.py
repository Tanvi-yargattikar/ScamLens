"""Train on first run, then start ScamLens at http://localhost:8000."""
import os, subprocess, sys, threading, webbrowser
from pathlib import Path

os.chdir(Path(__file__).parent)
DATA = "data/raw/spam_ham_india.csv"
steps = [
    ("models/scamlens_char_model.joblib", ["ml.models.train", DATA]),
    ("results/split_comparison.json", ["ml.evaluation.split_comparison", DATA]),
    ("results/robustness.json", ["ml.experiments.robustness", DATA]),
    ("results/efficiency.json", ["ml.experiments.benchmarks", DATA]),
]
if not Path(DATA).is_file():
    print("Downloading the public dataset from Kaggle ...", flush=True)
    subprocess.run([sys.executable, "scripts/download_kaggle.py"], check=True)
for output, args in steps:
    if not Path("artifacts", output).is_file():
        print(f"First-time setup: {args[0]} ...", flush=True)
        subprocess.run([sys.executable, "-m", *args], check=True, stdout=subprocess.DEVNULL)

import uvicorn
if not os.getenv("NO_BROWSER"):
    threading.Timer(2, webbrowser.open, ["http://localhost:8000"]).start()
uvicorn.run("backend.app.main:app", host=os.getenv("HOST", "127.0.0.1"), port=8000)
