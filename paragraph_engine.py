
import cv2
import numpy as np

from PIL import Image, ImageOps


def _segment_horizontal_lines(image):

    image = ImageOps.exif_transpose(image).convert("RGB")

    rgb = np.array(image)

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    _, binary = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    # Ensure foreground is the smaller region.

    if np.mean(binary > 0) > 0.5:
        binary = 255 - binary

    height, width = binary.shape

    if np.count_nonzero(binary) == 0:
        return []

    # Join nearby character components horizontally.

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (max(3, width // 80), 3)
    )

    connected = cv2.dilate(
        binary, kernel, iterations=1
    )

    projection = np.count_nonzero(
        connected, axis=1
    )

    threshold = max(2, int(width * 0.003))

    active = projection >= threshold

    # Merge small vertical gaps within a line.

    gap = max(3, height // 150)

    active_uint8 = active.astype(np.uint8).reshape(-1, 1)

    active = cv2.morphologyEx(
        active_uint8,
        cv2.MORPH_CLOSE,
        np.ones((gap, 1), dtype=np.uint8)
    ).ravel().astype(bool)

    ranges = []
    start = None

    for row, value in enumerate(active):

        if value and start is None:
            start = row

        elif not value and start is not None:

            if row - start >= 5:
                ranges.append((start, row))

            start = None

    if start is not None:
        ranges.append((start, height))

    lines = []

    for top, bottom in ranges:

        top = max(0, top - 3)
        bottom = min(height, bottom + 3)

        region = binary[top:bottom, :]

        points = cv2.findNonZero(region)

        if points is None:
            continue

        x, y, w, h = cv2.boundingRect(points)

        left = max(0, x - 5)
        right = min(width, x + w + 5)

        if w < 5 or h < 5:
            continue

        crop = image.crop(
            (left, top, right, bottom)
        )

        lines.append(crop)

    return lines


def rotate_image(image, angle, background=0):

    h, w = image.shape[:2]

    matrix = cv2.getRotationMatrix2D(
        (w / 2, h / 2), angle, 1.0
    )

    cos = abs(matrix[0, 0])
    sin = abs(matrix[0, 1])

    new_w = int(h * sin + w * cos)
    new_h = int(h * cos + w * sin)

    matrix[0, 2] += new_w / 2 - w / 2
    matrix[1, 2] += new_h / 2 - h / 2

    return cv2.warpAffine(
        image,
        matrix,
        (new_w, new_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=background
    )


def estimate_skew(binary):

    scale = min(1.0, 1200 / binary.shape[1])

    small = cv2.resize(
        binary,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_AREA
    )

    angles = np.arange(-15, 15.1, 0.5)

    scores = []

    for angle in angles:

        rotated = rotate_image(small, angle)

        projection = np.sum(
            rotated.astype(np.float32) / 255,
            axis=1
        )

        scores.append(
            np.sum(projection ** 2)
        )

    return float(angles[np.argmax(scores)])


def extract_ink(rgb, mode="auto"):

    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

    blue_mask = cv2.inRange(
        hsv,
        np.array([90, 35, 25]),
        np.array([155, 255, 255])
    )

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    _, gray_mask = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    if np.mean(gray_mask > 0) > 0.5:
        gray_mask = 255 - gray_mask

    blue_coverage = np.mean(blue_mask > 0)

    # Detect meaningful blue ink without comparing
    # against background-contaminated grayscale pixels.

    if mode == "blue":

        mask = blue_mask
        ink_type = "Blue/Violet"

    elif mode == "grayscale":

        mask = gray_mask
        ink_type = "Grayscale"

    elif mode == "auto":

        if blue_coverage >= 0.005:

            mask = blue_mask
            ink_type = "Blue/Violet"

        else:

            mask = gray_mask
            ink_type = "Grayscale"

    else:

        raise ValueError("Invalid ink selection mode.")

    count, labels, stats, _ = (
        cv2.connectedComponentsWithStats(
            mask, connectivity=8
        )
    )

    cleaned = np.zeros_like(mask)

    # Preserve small Tamil vowel signs and pulli marks.

    min_area = max(
        3, min(8, int(mask.size * 0.000002))
    )

    for i in range(1, count):

        if stats[i, cv2.CC_STAT_AREA] >= min_area:
            cleaned[labels == i] = 255

    return cleaned, ink_type


def segment_lines(image, return_details=False, ink_mode="auto"):

    image = ImageOps.exif_transpose(
        image
    ).convert("RGB")

    rgb = np.array(image)

    gray = cv2.cvtColor(
        rgb, cv2.COLOR_RGB2GRAY
    )

    if int(gray.max()) - int(gray.min()) < 5:

        if return_details:
            return [], {
                "detected_lines": 0,
                "reason": "Blank image"
            }

        return []

    _, binary = cv2.threshold(
        gray, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    if np.mean(binary > 0) > 0.5:
        binary = 255 - binary

    angle = estimate_skew(binary)

    deskewed = rotate_image(
        rgb,
        angle,
        background=(255, 255, 255)
    )

    cleaned, ink_type = extract_ink(deskewed, mode=ink_mode)

    clean_image = Image.fromarray(
        255 - cleaned
    ).convert("RGB")

    lines = _segment_horizontal_lines(
        clean_image
    )

    details = {
        "deskew_angle": angle,
        "ink_type": ink_type,
        "detected_lines": len(lines)
    }

    if return_details:
        return lines, details

    return lines
