
"""
EzhuthuAI - CRNN-BiLSTM Tamil Handwriting Recognition
Standalone inference module.
"""

import json
import time
import unicodedata
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

from PIL import Image, ImageOps


IMG_HEIGHT = 48
IMG_WIDTH = 1152

BLANK_ID = 157
SPACE_ID = 156
PAD_ID = -1

PREBASE_SIGNS = {"ெ", "ே", "ை"}

TAMIL_CONSONANTS = set(
    "கஙசஞடணதநபமயரலவழளறனஜஷஸஹ"
)


def correct_tamil_unicode(text):

    corrected = []
    i = 0

    while i < len(text):

        char = text[i]

        if (
            char in PREBASE_SIGNS
            and i + 1 < len(text)
            and text[i + 1] in TAMIL_CONSONANTS
        ):
            corrected.append(text[i + 1])
            corrected.append(char)
            i += 2

        else:
            corrected.append(char)
            i += 1

    return unicodedata.normalize(
        "NFC", "".join(corrected)
    )


def preprocess_handwriting(image_path):

    with Image.open(image_path) as source:

        image = ImageOps.exif_transpose(source)
        image = image.convert("L")
        image = np.array(image)

    _, binary = cv2.threshold(
        image,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    if np.mean(binary) > 127:
        binary = 255 - binary

    coords = cv2.findNonZero(binary)

    if coords is None:
        raise ValueError("No handwriting detected.")

    x, y, w, h = cv2.boundingRect(coords)

    cropped = binary[y:y+h, x:x+w]

    scale = min(
        44 / h,
        (IMG_WIDTH - 8) / w
    )

    new_width = max(1, int(w * scale))
    new_height = max(1, int(h * scale))

    resized = cv2.resize(
        cropped,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )

    canvas = np.zeros(
        (IMG_HEIGHT, IMG_WIDTH),
        dtype=np.uint8
    )

    y_offset = (IMG_HEIGHT - new_height) // 2
    x_offset = 4

    canvas[
        y_offset:y_offset + new_height,
        x_offset:x_offset + new_width
    ] = resized

    input_length = min(
        288,
        max(
            1,
            int(np.ceil((new_width + x_offset + 4) / 4))
        )
    )

    return canvas[..., np.newaxis], input_length


class TamilHandwritingRecognizer:

    def __init__(self, package_dir=None):

        if package_dir is None:
            package_dir = Path(__file__).resolve().parent

        self.package_dir = Path(package_dir)

        model_path = (
            self.package_dir / "crnn_model.keras"
        )

        mapping_path = (
            self.package_dir / "tamil_unicode_mapping.json"
        )

        self.model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        with open(
            mapping_path,
            "r",
            encoding="utf-8"
        ) as file:

            mapping = json.load(file)

        self.id_to_char = {
            int(key): value
            for key, value in mapping.items()
        }

        self.id_to_char[SPACE_ID] = " "

    def decode(self, logits, input_length):

        logits = tf.transpose(
            tf.convert_to_tensor(
                logits,
                dtype=tf.float32
            ),
            [1, 0, 2]
        )

        decoded, _ = tf.nn.ctc_greedy_decoder(
            inputs=logits,
            sequence_length=tf.constant(
                [input_length],
                dtype=tf.int32
            ),
            merge_repeated=True,
            blank_index=BLANK_ID
        )

        tokens = tf.sparse.to_dense(
            decoded[0],
            default_value=PAD_ID
        ).numpy()[0]

        return "".join(
            self.id_to_char[int(token)]
            for token in tokens
            if int(token) not in {PAD_ID, BLANK_ID}
        )

    def recognize(self, image_path):

        start_time = time.perf_counter()

        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        processed, input_length = (
            preprocess_handwriting(image_path)
        )

        model_input = np.expand_dims(
            processed.astype(np.float32) / 255.0,
            axis=0
        )

        logits = self.model.predict(
            model_input,
            verbose=0
        )

        raw_text = self.decode(
            logits,
            input_length
        )

        recognized_text = correct_tamil_unicode(
            raw_text
        )

        elapsed = time.perf_counter() - start_time

        return {
            "filename": image_path.name,
            "raw_prediction": raw_text,
            "recognized_text": recognized_text,
            "ctc_input_length": int(input_length),
            "inference_time_seconds": round(elapsed, 4),
            "status": (
                "non_empty_prediction"
                if recognized_text.strip()
                else "empty_prediction"
            )
        }
