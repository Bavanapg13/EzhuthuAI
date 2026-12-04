"""EzhuthuAI unified Tamil handwriting recognition."""

from pathlib import Path
from threading import RLock
import sys
import time
import unicodedata

from PIL import Image


class EzhuthuAIEngine:

    SUPPORTED_MODELS = ("trocr", "crnn", "both")

    def __init__(self, app_dir=None):

        self.app_dir = (
            Path(app_dir)
            if app_dir is not None
            else Path(__file__).resolve().parent
        )

        self.crnn_dir = self.app_dir / "models" / "crnn"
        self.trocr_dir = self.app_dir / "models" / "trocr"

        self._crnn = None
        self._trocr = None
        self._lock = RLock()

    @staticmethod
    def normalize_text(text):

        text = unicodedata.normalize("NFC", text)

        return " ".join(text.split())

    @staticmethod
    def validate_image(image_path):

        path = Path(image_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Image not found: {path}"
            )

        with Image.open(path) as image:

            if image.format not in ("JPEG", "PNG"):
                raise ValueError(
                    "Only JPEG and PNG images are supported."
                )

            if image.width * image.height > 25000000:
                raise ValueError(
                    "Image exceeds the supported size."
                )

            image.verify()

        return path

    def load_crnn(self):

        if self._crnn is None:

            import tensorflow as tf

            for gpu in tf.config.list_physical_devices("GPU"):

                try:
                    tf.config.experimental.set_memory_growth(
                        gpu, True
                    )
                except RuntimeError:
                    pass

            sys.path.insert(0, str(self.crnn_dir))

            from crnn_inference import (
                TamilHandwritingRecognizer
            )

            self._crnn = TamilHandwritingRecognizer(
                package_dir=self.crnn_dir
            )

        return self._crnn

    def load_trocr(self):

        if self._trocr is None:

            sys.path.insert(0, str(self.trocr_dir))

            from trocr_inference import (
                TamilTrOCRRecognizer
            )

            self._trocr = TamilTrOCRRecognizer(
                package_dir=self.trocr_dir
            )

        return self._trocr

    def _recognize_single(self, image_path, model):

        start = time.perf_counter()

        if model == "crnn":

            recognizer = self.load_crnn()
            model_name = "CRNN-BiLSTM"

        elif model == "trocr":

            recognizer = self.load_trocr()
            model_name = "Fine-Tuned TrOCR"

        else:

            raise ValueError(
                f"Unsupported model: {model}"
            )

        result = recognizer.recognize(str(image_path))

        original = result["recognized_text"]
        normalized = self.normalize_text(original)

        return {
            "model": model_name,
            "filename": image_path.name,
            "original_prediction": original,
            "recognized_text": normalized,
            "character_count": len(normalized),
            "word_count": len(normalized.split()),
            "inference_time_seconds": float(
                result["inference_time_seconds"]
            ),
            "total_time_seconds": round(
                time.perf_counter() - start, 4
            ),
            "status": (
                "success"
                if normalized
                else "empty_prediction"
            )
        }

    def recognize(self, image_path, model="trocr"):

        model = model.lower().strip()

        if model not in self.SUPPORTED_MODELS:

            raise ValueError(
                "Choose trocr, crnn or both."
            )

        image_path = self.validate_image(image_path)

        with self._lock:

            if model == "both":

                return {
                    "crnn": self._recognize_single(
                        image_path, "crnn"
                    ),
                    "trocr": self._recognize_single(
                        image_path, "trocr"
                    )
                }

            return self._recognize_single(
                image_path, model
            )
