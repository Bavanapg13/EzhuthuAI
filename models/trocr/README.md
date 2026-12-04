# EzhuthuAI - Fine-Tuned Tamil TrOCR

## Overview

Tamil handwriting recognition using a Vision Transformer
encoder and an autoregressive Transformer decoder.

Base model: Artificial-Soul/meenakshi_tamil_trocr
Base revision: 62a1e4195956bab2ce44a49b85e3af555f9ed62a
Best epoch: 3
Vocabulary size: 76
Final space bias: 0.0

## Installation

    pip install -r requirements.txt

## Usage

    from trocr_inference import TamilTrOCRRecognizer

    recognizer = TamilTrOCRRecognizer()
    result = recognizer.recognize("handwriting.jpg")
    print(result["recognized_text"])

## Full mixed-domain validation

Samples: 1280
Exact-match accuracy: 61.09%
CER: 12.38%
WER: 33.32%

## Handwriting benchmark

Samples: 10
Exact-match accuracy: 90.00%
CER: 2.11%
WER: 9.09%

## Limitations

- Intended for single-line Tamil handwriting.
- Unfamiliar handwriting styles may reduce accuracy.
- Word spacing and long sequences remain challenging.
- Handwriting benchmark contains only 10 images.
- Benchmark was previously used for baseline evaluation.
- Validation data was used for model and decoding selection.
- GPU and CPU predictions may differ numerically.
- Compact checkpoint package, not a fully offline model.
- Initial loading requires the pinned Hugging Face base model.
- Base model download is approximately 2 GB.
- Cross-platform installation has not been verified.
- Blank-image rejection has not been implemented.

## Project

EzhuthuAI - Tamil Handwriting Recognition
Model 2: Fine-Tuned TrOCR Transformer
