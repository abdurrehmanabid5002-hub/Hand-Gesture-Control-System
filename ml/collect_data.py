"""Add an exported drawing to the labeled training set.

Example: python -m ml.collect_data output/drawings/drawing.png --label A
Collect several variations per label for a useful model.
"""

import argparse
from pathlib import Path
import shutil

from config import GESTURE_SAMPLES_DIR
from .preprocess import preprocess_image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="PNG/JPG exported from Air Writing")
    parser.add_argument(
        "--label", required=True, help="Expected letter or digit, such as A or 7"
    )
    parser.add_argument(
        "--data-dir", type=Path, default=GESTURE_SAMPLES_DIR / "writing"
    )
    args = parser.parse_args()
    if not args.image.is_file():
        parser.error(f"Image not found: {args.image}")
    label = args.label.strip().upper()
    if len(label) != 1 or not label.isalnum():
        parser.error("Label must be one letter or digit")
    output = args.data_dir / label
    output.mkdir(parents=True, exist_ok=True)
    # Validate with the exact same preprocessing used by training/prediction.
    sample = preprocess_image(args.image)
    if sample.max() == 0:
        parser.error("Drawing contains no visible ink")
    target = output / f"{args.image.stem}_{len(list(output.glob('*.png')))+1:04d}.png"
    shutil.copy2(args.image, target)
    print(f"Added labeled sample {target}")


if __name__ == "__main__":
    main()
