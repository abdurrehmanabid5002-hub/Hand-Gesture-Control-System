"""Predict the most likely character in an exported air-writing image."""

import argparse
from pathlib import Path

import joblib

from .preprocess import preprocess_image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument(
        "--model",
        type=Path,
        default=Path(__file__).resolve().parent / "writing_model.joblib",
    )
    args = parser.parse_args()
    if not args.model.is_file():
        parser.error(f"Trained model not found: {args.model}")
    model = joblib.load(args.model)
    sample = preprocess_image(args.image).reshape(1, -1)
    prediction = model.predict(sample)[0]
    confidence = (
        float(max(model.predict_proba(sample)[0]))
        if hasattr(model, "predict_proba")
        else None
    )
    print(
        f"Prediction: {prediction}"
        + (f"  (confidence {confidence:.1%})" if confidence is not None else "")
    )


if __name__ == "__main__":
    main()
