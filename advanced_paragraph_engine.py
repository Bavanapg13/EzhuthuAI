
from pathlib import Path
from PIL import Image, ImageOps
from difflib import SequenceMatcher
from collections import Counter
import cv2
import numpy as np
import unicodedata
import regex
import tempfile
import time
import math


def load_paragraph_v2(image_path):

    with Image.open(image_path) as opened:

        image = ImageOps.exif_transpose(
            opened
        ).convert("RGB")

    array = np.asarray(image)

    h, w = array.shape[:2]

    scale = min(
        1.0,
        2200 / max(h, w)
    )

    if scale < 1:

        array = cv2.resize(
            array,
            (
                max(1, int(w * scale)),
                max(1, int(h * scale))
            ),
            interpolation=cv2.INTER_AREA
        )

    return array


def extract_ink_v2(rgb, mode="blue"):

    if mode == "blue":

        hsv = cv2.cvtColor(
            rgb,
            cv2.COLOR_RGB2HSV
        )

        mask = cv2.inRange(
            hsv,
            np.array([90, 35, 25]),
            np.array([155, 255, 255])
        )

    elif mode == "grayscale":

        gray = cv2.cvtColor(
            rgb,
            cv2.COLOR_RGB2GRAY
        )

        background = cv2.GaussianBlur(
            gray,
            (0, 0),
            sigmaX=25
        )

        normalized = cv2.divide(
            gray,
            background,
            scale=255
        )

        mask = cv2.adaptiveThreshold(
            normalized,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            51,
            15
        )

    else:

        raise ValueError(
            "Unsupported ink mode"
        )

    return mask


def clean_components_v2(mask):

    h, w = mask.shape

    count, labels, stats, centroids = (
        cv2.connectedComponentsWithStats(
            mask,
            connectivity=8
        )
    )

    min_area = max(
        4,
        int(h * w * 0.000002)
    )

    cleaned = np.zeros_like(mask)

    component_heights = []

    for index in range(1, count):

        x, y, cw, ch, area = stats[index]

        if area < min_area:
            continue

        # Reject very long horizontal artifacts.

        if cw > 0.80 * w and ch < 0.025 * h:
            continue

        # Reject very long vertical artifacts.

        if ch > 0.85 * h and cw < 0.025 * w:
            continue

        # Reject likely page borders.

        if cw > 0.90 * w and ch > 0.90 * h:
            continue

        cleaned[labels == index] = 255

        if (
            ch >= 8
            and ch < 0.40 * h
            and cw >= 3
        ):

            component_heights.append(ch)

    if component_heights:

        char_height = float(
            np.percentile(
                component_heights,
                65
            )
        )

    else:

        char_height = max(
            12.0,
            h * 0.04
        )

    return cleaned, char_height


def rotate_mask_v2(mask, angle):

    h, w = mask.shape

    matrix = cv2.getRotationMatrix2D(
        (w / 2, h / 2),
        angle,
        1.0
    )

    cos = abs(matrix[0, 0])
    sin = abs(matrix[0, 1])

    new_w = int(np.ceil(h * sin + w * cos))
    new_h = int(np.ceil(h * cos + w * sin))

    matrix[0, 2] += (new_w - w) / 2
    matrix[1, 2] += (new_h - h) / 2

    return cv2.warpAffine(
        mask,
        matrix,
        (new_w, new_h),
        flags=cv2.INTER_NEAREST,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0
    )


def deskew_v2(mask):

    h, w = mask.shape

    scale = min(
        1.0,
        1000 / max(h, w)
    )

    small = cv2.resize(
        mask,
        (
            max(1, int(w * scale)),
            max(1, int(h * scale))
        ),
        interpolation=cv2.INTER_NEAREST
    )

    best_score = -1
    best_angle = 0.0

    for angle in np.arange(
        -10, 10.1, 0.5
    ):

        rotated = rotate_mask_v2(
            small,
            float(angle)
        )

        projection = (
            rotated > 0
        ).sum(axis=1).astype(float)

        score = float(
            np.sum(projection ** 2)
        )

        if score > best_score:

            best_score = score
            best_angle = float(angle)

    return (
        rotate_mask_v2(mask, best_angle),
        best_angle
    )


def active_regions_v2(active):

    regions = []
    start = None

    for index, value in enumerate(active):

        if value and start is None:
            start = index

        elif not value and start is not None:

            regions.append(
                (start, index)
            )

            start = None

    if start is not None:

        regions.append(
            (start, len(active))
        )

    return regions


def detect_line_regions_v2(
    mask,
    char_height
):

    projection = (
        mask > 0
    ).sum(axis=1).astype(np.float32)

    if projection.max() == 0:

        return [], projection

    smooth_size = max(
        3,
        int(char_height * 0.12)
    )

    if smooth_size % 2 == 0:
        smooth_size += 1

    smooth = cv2.GaussianBlur(
        projection.reshape(-1, 1),
        (1, smooth_size),
        0
    ).ravel()

    threshold = max(
        2.0,
        float(smooth.max()) * 0.035
    )

    active = smooth >= threshold

    regions = active_regions_v2(active)

    # Join nearby fragments belonging to
    # the same handwritten line.

    max_gap = max(
        3,
        int(char_height * 0.16)
    )

    merged = []

    for start, end in regions:

        if (
            merged
            and start - merged[-1][1] <= max_gap
        ):

            merged[-1] = (
                merged[-1][0],
                end
            )

        else:

            merged.append(
                (start, end)
            )

    # Search for deep projection valleys
    # inside unusually tall regions.

    def split_tall_region(start, end, depth=0):

        height = end - start

        if (
            height < 2.1 * char_height
            or depth >= 4
        ):

            return [(start, end)]

        margin = max(
            5,
            int(char_height * 0.55)
        )

        left = start + margin
        right = end - margin

        if right <= left:

            return [(start, end)]

        split = left + int(
            np.argmin(smooth[left:right])
        )

        left_peak = float(
            smooth[start:split].max()
        )

        right_peak = float(
            smooth[split:end].max()
        )

        valley = float(smooth[split])

        if valley <= 0.25 * min(
            left_peak,
            right_peak
        ):

            return (
                split_tall_region(
                    start,
                    split,
                    depth + 1
                )
                +
                split_tall_region(
                    split,
                    end,
                    depth + 1
                )
            )

        return [(start, end)]

    refined = []

    for start, end in merged:

        refined.extend(
            split_tall_region(start, end)
        )

    # Remove tiny isolated candidate regions.

    valid_regions = []

    min_height = max(
        5,
        int(char_height * 0.28)
    )

    min_width = max(
        8,
        int(char_height * 0.65)
    )

    for start, end in refined:

        region = mask[start:end]

        points = cv2.findNonZero(region)

        if points is None:
            continue

        x, y, w, h = cv2.boundingRect(
            points
        )

        if h < min_height and w < min_width:
            continue

        valid_regions.append(
            (start, end)
        )

    return valid_regions, smooth


def create_line_crops_v2(
    mask,
    regions,
    char_height
):

    crops = []

    padding = max(
        3,
        int(char_height * 0.12)
    )

    for index, (start, end) in enumerate(
        regions
    ):

        previous_end = (
            regions[index - 1][1]
            if index > 0 else 0
        )

        next_start = (
            regions[index + 1][0]
            if index + 1 < len(regions)
            else mask.shape[0]
        )

        lower_limit = (
            previous_end + start
        ) // 2

        upper_limit = (
            end + next_start
        ) // 2

        top = max(
            0,
            lower_limit,
            start - padding
        )

        bottom = min(
            mask.shape[0],
            upper_limit,
            end + padding
        )

        region = mask[top:bottom]

        points = cv2.findNonZero(region)

        if points is None:
            continue

        x, y, w, h = cv2.boundingRect(
            points
        )

        crop = region[
            y:y+h,
            x:x+w
        ]

        # White background, black handwriting.

        crop = 255 - crop

        crop = cv2.copyMakeBorder(
            crop,
            padding,
            padding,
            padding,
            padding,
            cv2.BORDER_CONSTANT,
            value=255
        )

        crops.append(
            Image.fromarray(crop).convert("RGB")
        )

    return crops


def segmentation_quality_v2(
    crops,
    char_height
):

    if not crops:
        return -100.0

    heights = np.array([
        image.height
        for image in crops
    ], dtype=float)

    widths = np.array([
        image.width
        for image in crops
    ], dtype=float)

    median_height = np.median(heights)

    variation = (
        np.median(
            np.abs(heights - median_height)
        )
        / max(1, median_height)
    )

    tiny = np.mean(
        (heights < 0.5 * char_height)
        |
        (widths < 0.8 * char_height)
    )

    tall = np.mean(
        heights > 3.2 * char_height
    )

    return float(
        1.0
        - variation
        - 2.0 * tiny
        - 1.5 * tall
    )


def segment_paragraph_v2(image_path):

    rgb = load_paragraph_v2(image_path)

    candidates = []

    for mode in ["blue", "grayscale"]:

        mask = extract_ink_v2(
            rgb,
            mode
        )

        cleaned, char_height = (
            clean_components_v2(mask)
        )

        deskewed, angle = deskew_v2(
            cleaned
        )

        regions, projection = (
            detect_line_regions_v2(
                deskewed,
                char_height
            )
        )

        crops = create_line_crops_v2(
            deskewed,
            regions,
            char_height
        )

        quality = segmentation_quality_v2(
            crops,
            char_height
        )

        candidates.append({

            "mode": mode,

            "lines": crops,

            "mask": deskewed,

            "projection": projection,

            "regions": regions,

            "deskew_angle": angle,

            "character_height": char_height,

            "quality_score": quality,

            "detected_lines": len(crops)
        })

    # Select using image geometry only.
    # Expected text and line counts are NOT used.

    selected = max(
        candidates,
        key=lambda item: item["quality_score"]
    )

    return selected, candidates


def normalize_text(text):

    text = unicodedata.normalize(
        "NFC", str(text)
    )

    return " ".join(text.split())


def tamil_graphemes(text):

    return regex.findall(
        r"\X", normalize_text(text)
    )


def similarity(text1, text2):

    return SequenceMatcher(
        None,
        tamil_graphemes(text1),
        tamil_graphemes(text2)
    ).ratio()


def segment_words(line_image, gap_factor=0.32):

    gray = np.asarray(
        as_pil(line_image).convert("L")
    )

    _, binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # Ensure white ink on black background.

    if np.mean(binary == 255) > 0.5:
        binary = 255 - binary

    points = cv2.findNonZero(binary)

    if points is None:
        return []

    x, y, w, h = cv2.boundingRect(points)

    binary = binary[y:y+h, x:x+w]

    # Remove very small isolated noise components.

    count, labels, stats, _ = (
        cv2.connectedComponentsWithStats(
            binary, connectivity=8
        )
    )

    clean = np.zeros_like(binary)

    for index in range(1, count):

        area = stats[
            index, cv2.CC_STAT_AREA
        ]

        if area >= 3:
            clean[labels == index] = 255

    if not np.any(clean):
        return []

    projection = np.any(
        clean > 0, axis=0
    )

    occupied = np.flatnonzero(projection)

    if len(occupied) == 0:
        return []

    # Estimate gaps between foreground regions.

    gaps = []

    for left, right in zip(
        occupied[:-1], occupied[1:]
    ):

        gap = int(right - left - 1)

        if gap > 0:
            gaps.append(
                (int(left), int(right), gap)
            )

    minimum_gap = max(
        4, int(h * gap_factor)
    )

    boundaries = [0]

    for left, right, gap in gaps:

        if gap >= minimum_gap:

            boundaries.append(
                (left + right) // 2
            )

    boundaries.append(clean.shape[1])

    words = []

    for start, end in zip(
        boundaries[:-1], boundaries[1:]
    ):

        crop = clean[:, start:end]

        points = cv2.findNonZero(crop)

        if points is None:
            continue

        cx, cy, cw, ch = cv2.boundingRect(
            points
        )

        if cw < 2 or ch < 3:
            continue

        crop = crop[
            cy:cy+ch,
            cx:cx+cw
        ]

        # Convert to dark ink on white background.

        crop = 255 - crop

        crop = cv2.copyMakeBorder(
            crop,
            5, 5, 5, 5,
            cv2.BORDER_CONSTANT,
            value=255
        )

        words.append(
            Image.fromarray(crop).convert("RGB")
        )

    return words


def hybrid_selection(
    crnn_text,
    trocr_text,
    word_text
):

    candidates = {
        "CRNN line": normalize_text(crnn_text),
        "TrOCR line": normalize_text(trocr_text),
        "TrOCR words": normalize_text(word_text)
    }

    available = {
        name: text
        for name, text in candidates.items()
        if text
    }

    if not available:

        return {
            "text": "",
            "selected_method": "None",
            "agreement_score": 0.0,
            "needs_review": True,
            "candidates": candidates
        }

    scores = {}

    for name, text in available.items():

        other_texts = [
            other_text
            for other_name, other_text
            in available.items()
            if other_name != name
        ]

        scores[name] = (
            float(np.mean([
                similarity(text, other)
                for other in other_texts
            ]))
            if other_texts else 0.0
        )

    # Select the candidate with greatest agreement.
    # TrOCR line recognition is the tie-breaker.

    preference = {
        "TrOCR line": 2,
        "TrOCR words": 1,
        "CRNN line": 0
    }

    selected = max(
        available,
        key=lambda name: (
            scores[name],
            preference[name]
        )
    )

    unanimous = (
        len(available) == 3
        and len(set(available.values())) == 1
    )

    return {
        "text": available[selected],
        "selected_method": selected,
        "agreement_score": scores[selected],
        "needs_review": not unanimous,
        "candidates": candidates
    }


def recognize_advanced(image_path, engine):

    started = time.perf_counter()

    selected, candidates = segment_paragraph_v2(
        image_path
    )

    lines = selected["lines"]

    if not lines:
        raise ValueError(
            "No handwriting detected. "
            "Please upload a clearer image."
        )

    if len(lines) > 30:
        raise ValueError(
            "Maximum 30 candidate lines supported."
        )

    records = []

    with tempfile.TemporaryDirectory() as folder:

        folder = Path(folder)

        def infer(image, model):

            path = folder / "sample.png"

            image.convert("RGB").save(path)

            result = engine.recognize(
                path,
                model=model
            )

            return normalize_text(
                result["recognized_text"]
            )

        for index, line in enumerate(lines, 1):

            crnn_text = infer(line, "crnn")

            trocr_text = infer(line, "trocr")

            words = segment_words(
                line,
                gap_factor=0.32
            )

            if len(words) > 100:
                raise ValueError(
                    "Excessive word segments detected. "
                    "Please crop the image."
                )

            word_predictions = [
                infer(word, "trocr")
                for word in words
            ]

            word_text = normalize_text(
                " ".join(word_predictions)
            )

            hybrid = hybrid_selection(
                crnn_text,
                trocr_text,
                word_text
            )

            records.append({

                "line_number": index,

                "image": line,

                "crnn": crnn_text,

                "trocr": trocr_text,

                "words": word_text,

                "word_predictions": word_predictions,

                "hybrid": normalize_text(
                    hybrid["text"]
                ),

                "selected_method": hybrid.get(
                    "selected_method", "Unknown"
                ),

                "agreement_score": float(
                    hybrid["agreement_score"]
                ),

                "needs_review": bool(
                    hybrid["needs_review"]
                )
            })

    return {

        "text": "\n".join(
            row["hybrid"] for row in records
        ),

        "lines": records,

        "detected_lines": len(records),

        "review_lines": sum(
            row["needs_review"]
            for row in records
        ),

        "ink_mode": selected["mode"],

        "deskew_angle": float(
            selected["deskew_angle"]
        ),

        "processing_time": round(
            time.perf_counter() - started, 2
        ),

        "transcription_confirmed": False,

        "assessment_allowed": False
    }


def as_pil(image):

    if isinstance(image, Image.Image):
        return image.convert("RGB")

    array = np.asarray(image)

    if array.dtype != np.uint8:

        if array.max() <= 1:
            array = array * 255

        array = np.clip(
            array, 0, 255
        ).astype(np.uint8)

    return Image.fromarray(array).convert("RGB")
