
"""
EzhuthuAI - Tamil Handwriting Recognition
Fine-tuned TrOCR inference module.
"""

import json
import time
import unicodedata

from pathlib import Path
from contextlib import nullcontext

import torch

from PIL import Image, ImageOps

from transformers import (
    AutoTokenizer,
    AutoImageProcessor,
    VisionEncoderDecoderModel,
    LogitsProcessor,
    LogitsProcessorList
)


class SpaceBiasProcessor(LogitsProcessor):

    def __init__(self, space_id, bias):

        self.space_id = int(space_id)
        self.bias = float(bias)

    def __call__(self, input_ids, scores):

        scores = scores.clone()

        scores[:, self.space_id] += self.bias

        if input_ids.shape[1] == 1:

            scores[:, self.space_id] = float("-inf")

        previous_is_space = (
            input_ids[:, -1] == self.space_id
        )

        scores[
            previous_is_space,
            self.space_id
        ] = float("-inf")

        return scores


class TamilTrOCRRecognizer:

    def __init__(self, package_dir=None, device=None):

        self.package_dir = (

            Path(package_dir)

            if package_dir is not None

            else Path(__file__).resolve().parent

        )

        with open(

            self.package_dir /
            "inference_config.json",

            encoding="utf-8"

        ) as file:

            self.config = json.load(file)

        self.device = torch.device(

            device

            if device is not None

            else (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )

        )

        self.dtype = (

            torch.float16

            if self.device.type == "cuda"

            else torch.float32

        )

        self.tokenizer = AutoTokenizer.from_pretrained(

            str(
                self.package_dir / "tokenizer"
            ),

            use_fast=True

        )

        self.image_processor = (
            AutoImageProcessor.from_pretrained(

                str(
                    self.package_dir /
                    "image_processor"
                )

            )
        )

        self.model = (
            VisionEncoderDecoderModel.from_pretrained(

                self.config["base_model"],

                revision=self.config["base_revision"],

                torch_dtype=self.dtype,

                low_cpu_mem_usage=True,

                use_safetensors=True

            ).to(self.device)
        )

        decoder = self.model.decoder

        decoder.resize_token_embeddings(

            len(self.tokenizer),

            mean_resizing=False

        )

        self.model.config.decoder.vocab_size = (
            len(self.tokenizer)
        )

        decoder.config.vocab_size = (
            len(self.tokenizer)
        )

        self.model.config.vocab_size = (
            len(self.tokenizer)
        )

        for config in [

            self.model.config,

            self.model.generation_config

        ]:

            config.pad_token_id = (
                self.tokenizer.pad_token_id
            )

            config.bos_token_id = (
                self.tokenizer.bos_token_id
            )

            config.eos_token_id = (
                self.tokenizer.eos_token_id
            )

            config.decoder_start_token_id = (
                self.tokenizer.bos_token_id
            )

        self.model.generation_config.max_length = (
            self.config["maximum_sequence_length"]
        )

        self.model.config.decoder.use_cache = False

        decoder.config.use_cache = False

        checkpoint = torch.load(

            self.package_dir /
            "trained_weights.pt",

            map_location="cpu",

            weights_only=True

        )

        assert checkpoint["model_id"] == (
            self.config["base_model"]
        )

        assert checkpoint["model_revision"] == (
            self.config["base_revision"]
        )

        assert checkpoint["vocabulary_size"] == (
            len(self.tokenizer)
        )

        parameters = dict(
            self.model.named_parameters()
        )

        with torch.no_grad():

            for name, tensor in (

                checkpoint["trainable_state"].items()

            ):

                assert name in parameters

                assert parameters[name].shape == (
                    tensor.shape
                )

                parameters[name].data = tensor.to(

                    device=self.device,

                    dtype=torch.float32

                ).clone()

        for parameter in self.model.parameters():

            parameter.requires_grad = False

        self.model.eval()

    def recognize(self, image_path):

        image_path = Path(image_path)

        if not image_path.exists():

            raise FileNotFoundError(
                str(image_path)
            )

        with Image.open(image_path) as source:

            image = ImageOps.exif_transpose(
                source
            ).convert("RGB")

        image = image.resize(

            (384, 384),

            Image.Resampling.BILINEAR

        )

        pixels = self.image_processor(

            images=image,

            return_tensors="pt",

            do_resize=False

        ).pixel_values.to(self.device)

        processors = LogitsProcessorList()

        if self.config["space_bias"] != 0:

            processors.append(

                SpaceBiasProcessor(

                    self.config["space_token_id"],

                    self.config["space_bias"]

                )

            )

        context = (

            torch.autocast(

                device_type="cuda",

                dtype=torch.float16

            )

            if self.device.type == "cuda"

            else nullcontext()

        )

        if self.device.type == "cuda":

            torch.cuda.synchronize()

        start = time.perf_counter()

        with torch.inference_mode():

            with context:

                generated_ids = self.model.generate(

                    pixel_values=pixels,

                    max_length=self.config[
                        "maximum_sequence_length"
                    ],

                    num_beams=self.config[
                        "num_beams"
                    ],

                    early_stopping=True,

                    use_cache=True,

                    logits_processor=processors

                )

        if self.device.type == "cuda":

            torch.cuda.synchronize()

        duration = time.perf_counter() - start

        prediction = self.tokenizer.batch_decode(

            generated_ids,

            skip_special_tokens=True,

            clean_up_tokenization_spaces=False

        )[0]

        prediction = unicodedata.normalize(

            "NFC",

            prediction

        ).strip()

        return {

            "filename": image_path.name,

            "recognized_text": prediction,

            "inference_time_seconds": duration,

            "space_bias": self.config["space_bias"],

            "device": str(self.device),

            "status": (

                "non_empty_prediction"

                if prediction

                else "empty_prediction"

            )

        }
