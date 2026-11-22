"""Train the optional character recognizer from labeled exported drawings."""

import argparse
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from config import GESTURE_SAMPLES_DIR
from .preprocess import preprocess_image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir", type=Path, default=GESTURE_SAMPLES_DIR / "writing"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "writing_model.joblib",
    )
    args = parser.parse_args()
    paths = sorted(
        p
        for p in args.data_dir.glob("*/*")
        if p.suffix.lower() in (".png", ".jpg", ".jpeg")
    )
    if len(paths) < 10:
        parser.error(f"Need at least 10 labeled samples; found {len(paths)}")
    labels = [p.parent.name for p in paths]
    if len(set(labels)) < 2:
        parser.error("Need examples from at least two different labels")
    X = np.stack([preprocess_image(path).ravel() for path in paths])
    y = np.asarray(labels)
    counts = {label: labels.count(label) for label in set(labels)}
    stratify = y if min(counts.values()) >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )
    model = make_pipeline(
        StandardScaler(), SVC(kernel="rbf", probability=True, class_weight="balanced")
    )
    model.fit(X_train, y_train)
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, args.output)
    print(f"Saved model to {args.output}")


if __name__ == "__main__":
    main()
