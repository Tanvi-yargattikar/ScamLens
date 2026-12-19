
"""Download the ScamLens dataset safely using KaggleHub."""

from pathlib import Path
import shutil
import kagglehub


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "data" / "raw"
TARGET_FILE = OUTPUT_DIR / "spam_ham_india.csv"

DATASET_SLUG = "junioralive/india-spam-sms-classification"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Avoid downloading if the required dataset is already available.
    if TARGET_FILE.exists() and TARGET_FILE.stat().st_size > 0:
        print(f"Dataset already exists: {TARGET_FILE}")
        return

    print("Downloading dataset using KaggleHub...")

    try:
        # Let KaggleHub manage its own cache.
        downloaded_path = Path(
            kagglehub.dataset_download(DATASET_SLUG)
        )

        print(f"Downloaded dataset location: {downloaded_path}")

        # Find CSV files in the downloaded dataset.
        csv_files = list(downloaded_path.rglob("*.csv"))

        if not csv_files:
            raise FileNotFoundError(
                "No CSV files found in the downloaded Kaggle dataset."
            )

        # Prefer the expected filename or a spam-related filename.
        preferred = [
            file for file in csv_files
            if file.name.lower() == "spam_ham_india.csv"
        ]

        if not preferred:
            preferred = [
                file for file in csv_files
                if "spam" in file.name.lower()
            ]

        if len(preferred) == 1:
            source_file = preferred[0]
        elif len(csv_files) == 1:
            source_file = csv_files[0]
        else:
            raise RuntimeError(
                "Multiple CSV files found. Please inspect the dataset: "
                + ", ".join(str(f) for f in csv_files)
            )

        shutil.copy2(source_file, TARGET_FILE)

        print(f"Dataset successfully saved to: {TARGET_FILE}")

    except Exception as exc:
        raise SystemExit(
            f"Dataset setup failed: {type(exc).__name__}: {exc}\n"
            "Check Kaggle access and dataset permissions."
        ) from exc


if __name__ == "__main__":
    main()
