# EzhuthuAI | எழுத்து AI

### AI-Powered Tamil Handwriting Recognition and Personalized Learning

![Version](https://img.shields.io/badge/version-1.2.1-teal)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Application-red)
![Tests](https://img.shields.io/badge/Automated_Tests-Passed-green)

## Live Application

https://ezhuthuai.streamlit.app/

## Overview

EzhuthuAI is an AI-powered Tamil handwriting recognition
and personalized writing practice application.

The system combines deep learning, transformer-based OCR,
Tamil Unicode processing, paragraph segmentation,
and adaptive educational recommendations.

## Key Features

- Tamil handwritten word recognition
- Multi-word and sentence recognition
- CRNN-BiLSTM with CTC decoding
- Fine-tuned TrOCR Transformer
- Side-by-side model comparison
- Multi-line paragraph recognition
- Automatic ink colour detection
- Image deskewing and preprocessing
- Grapheme-level writing assessment
- Targeted Tamil letter recommendations
- Adaptive practice difficulty
- Personalized seven-day learning plans
- Learning progress visualization
- Tamil Unicode PDF reports
- Editable recognition results

## System Architecture

```mermaid
flowchart TD
    A[Handwritten Tamil Image] --> B[Image Validation]
    B --> C[Image Preprocessing]
    C --> D{Recognition Model}
    D --> E[CRNN-BiLSTM]
    D --> F[Fine-Tuned TrOCR]
    E --> G[Tamil Unicode Text]
    F --> G
    G --> H[Confirmed Transcription]
    H --> I[Grapheme-Level Assessment]
    I --> J[Error Classification]
    J --> K[Personalized Practice]
    K --> L[Progress Analytics]
    L --> M[PDF Reports]
```

## Dataset

The project uses the uTHCD Tamil handwritten character
dataset and derived sequence datasets.

| Dataset property | Value |
|---|---:|
| Original labelled images | 62,870 |
| Original test images | 28,080 |
| Cleaned labelled images | 62,858 |
| Character classes | 156 |
| Character training samples | 50,286 |
| Character validation samples | 6,286 |
| Character test samples | 6,286 |
| Mixed-domain training sequences | 8,192 |
| Mixed-domain validation sequences | 1,280 |

## Model 1: CRNN-BiLSTM

The first recognition model combines convolutional
feature extraction, bidirectional LSTM layers,
and Connectionist Temporal Classification.

- Total parameters: 410,014
- Grayscale image input
- Bidirectional sequence modelling
- CTC greedy decoding
- Tamil Unicode normalization

## Model 2: Fine-Tuned TrOCR

The second model uses a pretrained Tamil handwriting
transformer adapted for multi-word recognition.

- Vision Transformer encoder
- Autoregressive transformer decoder
- Extended Tamil tokenizer with space support
- Approximately 506.83 million total parameters
- Approximately 16.87 million trainable parameters
- Partial fine-tuning
- Beam-search decoding

Pretrained model:

https://huggingface.co/Artificial-Soul/meenakshi_tamil_trocr

## Experimental Results

### Handwritten Evaluation - 20 Images

| Metric | CRNN-BiLSTM | Fine-Tuned TrOCR |
|---|---:|---:|
| Exact match accuracy | 35.00% | 65.00% |
| Character Error Rate | 23.89% | 6.48% |
| Word Error Rate | 64.86% | 35.14% |
| Single-word accuracy | 44.44% | 100.00% |
| Multi-word accuracy | 27.27% | 36.36% |

TrOCR achieved a 30 percentage-point improvement
in exact match accuracy and approximately 72.86%
relative reduction in Character Error Rate.

The single-word evaluation contains nine images.
These results represent a small project benchmark
and should not be generalized to all handwriting.

### Mixed-Domain Validation - 1,280 Sequences

| Metric | CRNN-BiLSTM | Fine-Tuned TrOCR |
|---|---:|---:|
| Exact match accuracy | 60.55% | 61.09% |
| Character Error Rate | 5.42% | 12.38% |
| Word Error Rate | 22.64% | 33.32% |

CRNN metrics use Unicode-corrected predictions.

TrOCR performed better on the small handwritten
benchmark, while CRNN achieved lower error rates
on the mixed-domain validation dataset.

## Paragraph Recognition

The paragraph recognition module supports:

- Automatic ink detection
- Blue and violet ink extraction
- Grayscale handwriting processing
- Image deskewing
- Horizontal line segmentation
- Individual line recognition
- Combined paragraph transcription

A three-line handwritten paragraph was successfully
segmented into three candidate lines.

Paragraph recognition remains experimental.

## Personalized Learning

The learning engine compares expected Tamil text
with a user-confirmed transcription using
grapheme-level edit distance.

It identifies:

- Missing characters
- Extra characters
- Character substitutions
- Similar Tamil letter confusion
- Vowel-sign and pulli errors
- Word-spacing errors

### Example Assessment

Expected text: கல்வி

Confirmed transcription: கள்வி

Assessment accuracy: 66.67%

Priority letter forms: ல் and ள்

The rule-based recommendation engine provides
targeted letters, words, sentences, paragraphs,
repetition counts and seven-day practice schedules.

The assessment measures transcription correctness,
not handwriting stroke quality.

## PDF Reports

EzhuthuAI supports five downloadable report categories:

1. Handwriting recognition report
2. Personalized learning report
3. Learning progress report
4. Paragraph recognition report
5. Model performance evaluation report

Tamil text is rendered using Unicode-compatible
fonts and text shaping.

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| Deep Learning | TensorFlow, PyTorch |
| Transformers | Hugging Face Transformers |
| Image Processing | OpenCV, Pillow |
| Data Analysis | NumPy, Pandas |
| Visualization | Matplotlib, Altair |
| Application | Streamlit |
| PDF Generation | fpdf2, HarfBuzz |
| Version Control | Git, GitHub, Git LFS |
| Deployment | Streamlit Community Cloud |

## Installation

Clone the repository using an account with access.

```bash
git lfs install
git clone https://github.com/Bavanapg13/EzhuthuAI.git
cd EzhuthuAI
git lfs pull
python -m venv .venv
```

Activate the virtual environment, then run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Use Python 3.13 and install the required dependencies.

The first TrOCR initialization requires access to
the pretrained Hugging Face model and sufficient memory.

## Automated Testing

| Test category | Result |
|---|---|
| Python source modules | 7/7 passed |
| Learning scenarios | 6/6 passed |
| Application pages | 4/4 passed |
| PDF generation scenarios | 7/7 passed |
| Progress chart scenarios | 4/4 passed |
| Altair specification validation | 4/4 passed |
| Chart detection | 4/4 passed |
| Legacy history handling | Passed |
| Dependency validation | Passed |

Automated regression testing is complete.

Production browser rendering, mobile compatibility,
PDF visual layout and live image-upload behaviour
require separate manual verification.

## Limitations

- Recognition depends on handwriting quality.
- Multi-word recognition requires further improvement.
- The handwritten evaluation dataset is small.
- Paragraph segmentation assumes clear single-column text.
- Learning history is stored within the browser session.
- Personalized recommendations are rule-based.
- Initial transformer loading may take additional time.
- Educational effectiveness requires a controlled user study.

## Future Enhancements

- Larger and more diverse Tamil handwriting datasets
- Improved sentence and paragraph recognition
- Persistent learner profiles and progress storage
- Tamil language-model-assisted decoding
- Mobile-first handwriting practice
- Handwriting stroke-quality assessment
- Controlled educational effectiveness studies

## References

TrOCR: Transformer-based Optical Character Recognition
with Pre-trained Models:

https://arxiv.org/abs/2109.10282

Indic TrOCR:

https://github.com/iitb-research-code/indic-trocr

Tamil pretrained TrOCR:

https://huggingface.co/Artificial-Soul/meenakshi_tamil_trocr

## Licensing

Third-party models, datasets, fonts and dependencies
remain subject to their respective licenses.

Public redistribution requires verification of the
applicable model and dataset license terms.

## Developer

**Bavana P G**

B.Tech Information Technology

Sri Sairam Engineering College, Chennai

Developed as an AI and Machine Learning
internship project.

---

**EzhuthuAI - Preserving Tamil through Artificial Intelligence**
