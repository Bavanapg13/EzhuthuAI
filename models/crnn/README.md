# EzhuthuAI - Model 1: CRNN-BiLSTM

Version: 1.0.0

## Overview

EzhuthuAI is a Tamil handwritten text recognition
project. Model 1 combines convolutional neural
networks, bidirectional LSTM layers and CTC decoding.

## Architecture

- CNN-based visual feature extraction
- Bidirectional LSTM sequence modelling
- CTC greedy decoding
- Tamil Unicode post-processing
- Input: 48 x 1152 grayscale image
- Output: 288 time steps and 158 classes
- Total parameters: 410,014

## Evaluation

| Dataset | Samples | Accuracy | CER | WER |
|---|---:|---:|---:|---:|
| Mixed-domain validation | 1280 | 60.55% | 5.42% | 22.64% |
| Initial development handwriting | 8 | 87.50% | 11.27% | 27.27% |
| Extended independent handwriting | 10 | 40.00% | 14.74% | 63.64% |

CER is measured using Unicode codepoints.

The initial development samples were used during
preprocessing selection. The extended test was
evaluated after preprocessing was frozen.

These datasets differ and their results should not
be interpreted as directly comparable benchmarks.

## Reproducibility

- Independent Python execution: PASSED
- Model reload: PASSED
- Matching predictions: 10/10
- Reproducibility: 100%
- Missing file handling: PASSED
- Blank image handling: PASSED
- Invalid image handling: PASSED

Reproducibility is not recognition accuracy.

## Installation

Create a compatible Python environment and run:

    pip install -r requirements.txt

The dependencies are recorded from the development
environment. Fresh installation on other platforms
has not yet been verified.

## Usage

From the extracted model package directory:

    from crnn_inference import TamilHandwritingRecognizer

    recognizer = TamilHandwritingRecognizer()

    result = recognizer.recognize("handwriting.jpg")

    print(result["recognized_text"])

## Recommended Input

- One handwritten Tamil word or line
- Plain white background
- Dark blue or black handwriting
- No borders or unnecessary markings
- Clear and properly cropped image

## Limitations

The model remains an experimental baseline.
Recognition quality varies across handwriting styles.
Complex words, initial characters and spaces may be
misrecognized. Unicode correction is heuristic.

Paragraph segmentation is not supported.

Ten additional planned handwriting samples remain
pending for broader sentence-level evaluation.

## Next Development Phase

Model 2: TrOCR Transformer.

Both models will be evaluated on shared test samples
for a fair comparison.

## Status

Baseline implementation: COMPLETED
Standalone inference: VERIFIED
Broader handwriting evaluation: PENDING
Production readiness: NOT CLAIMED