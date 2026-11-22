"""Shared handwriting image preprocessing (28x28, centered, ink on dark)."""

from pathlib import Path

import cv2
import numpy as np


def preprocess_image(path_or_image):
    image = (
        cv2.imread(str(path_or_image), cv2.IMREAD_UNCHANGED)
        if isinstance(path_or_image, (str, Path))
        else path_or_image
    )
    if image is None:
        raise ValueError(f"Could not read image: {path_or_image}")
    if image.ndim == 3 and image.shape[2] == 4:
        # Composite transparent drawing pixels over black.
        image = image[:, :, :3]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image.copy()
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if mask.mean() > 127:
        mask = 255 - mask
    ys, xs = np.where(mask > 0)
    canvas = np.zeros((28, 28), dtype=np.uint8)
    if len(xs):
        crop = mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        scale = 20 / max(crop.shape)
        resized = cv2.resize(
            crop,
            (
                max(1, round(crop.shape[1] * scale)),
                max(1, round(crop.shape[0] * scale)),
            ),
        )
        y, x = (28 - resized.shape[0]) // 2, (28 - resized.shape[1]) // 2
        canvas[y : y + resized.shape[0], x : x + resized.shape[1]] = resized
    return canvas
