# EzhuthuAI

## Tamil Handwriting Recognition and Personalized Learning

EzhuthuAI is an AI-powered educational prototype that
recognizes Tamil handwriting and provides personalized
writing practice through grapheme-level error analysis.

## Key Features

- Tamil handwritten word and sentence recognition
- Dual-model recognition and comparison
- Automatic image deskewing
- Adaptive ink extraction
- Multi-line paragraph segmentation
- Tamil Unicode normalization
- Personalized writing error analysis
- Similar-letter confusion detection
- Word-spacing error detection
- Adaptive practice recommendations
- Session-based progress tracking
- Interactive Streamlit interface
- UTF-8 text export

## Model Architecture

### Model 1: CRNN-BiLSTM

- Convolutional Neural Network
- Bidirectional Long Short-Term Memory
- Connectionist Temporal Classification
- Total parameters: 410,014

### Model 2: Fine-Tuned TrOCR

- Vision Transformer encoder
- Transformer text decoder
- Extended Tamil tokenizer with space support
- Selective fine-tuning
- Total parameters: approximately 506.8 million
- Trainable parameters during fine-tuning: 3.33%

## Handwriting Benchmark

Evaluation conducted on 20 handwritten samples.

| Metric | CRNN-BiLSTM | Fine-Tuned TrOCR |
|---|---:|---:|
| Exact Match Accuracy | 35.00% | 65.00% |
| Character Error Rate | 23.89% | 6.48% |
| Word Error Rate | 64.86% | 35.14% |

TrOCR achieved 100% exact-match accuracy on the nine
single-word samples in this benchmark.

## Paragraph Recognition

Evaluation conducted on one real handwritten paragraph
containing three lines.

| Metric | CRNN-BiLSTM | TrOCR |
|---|---:|---:|
| Line Segmentation | 3/3 | 3/3 |
| Line Accuracy | 66.67% | 33.33% |
| Character Error Rate | 3.39% | 6.78% |
| Word Error Rate | 14.29% | 57.14% |

## Personalized Learning

The learning engine uses Unicode grapheme alignment
and rule-based error classification.

Supported error analysis:

- Similar Tamil letter confusion
- Missing characters
- Extra characters
- Vowel-sign errors
- Word-spacing errors

Students confirm or correct the recognized transcription
before receiving personalized writing feedback.

The application recommends exercises and adjusts practice
difficulty based on recent performance.

### Functional Testing

- OCR recognition test cases: 3/3 passed
- Simulated writing error cases: 4/4 passed
- Adaptive difficulty recommendation: Passed
- Progress tracking: Passed

These controlled tests verify software functionality,
not actual educational effectiveness.

## Technology Stack

- Python
- TensorFlow
- PyTorch
- Hugging Face Transformers
- OpenCV
- NumPy
- Pandas
- Streamlit
- Pillow
- Matplotlib
- JiWER

## Project Structure

    EzhuthuAI_App/
        app.py
        inference_engine.py
        learning_engine.py
        paragraph_engine.py
        personalized_learning.py
        requirements.txt
        README.md
        models/
            crnn/
            trocr/
        assets/
        results/
        .streamlit/

## Installation

Install the required dependencies:

    pip install -r requirements.txt

Launch the application:

    streamlit run app.py

The TrOCR model requires approximately 2 GB of pretrained
base weights during its first initialization if not cached.

A compatible GPU is recommended for faster recognition.

## Dataset and Model Attribution

- Tamil HWCR / uTHCD handwriting dataset
- Meenakshi Tamil TrOCR pretrained model:
  https://huggingface.co/Artificial-Soul/meenakshi_tamil_trocr
- Original TrOCR research:
  https://arxiv.org/abs/2109.10282

Third-party datasets and models remain subject to
their respective licenses.

## Limitations

- Limited real handwriting evaluation dataset
- Paragraph evaluation based on one real sample
- Real black-ink handwriting requires broader testing
- Recognition errors may require manual correction
- Personalized recommendations are rule-based
- Progress tracking is session-based
- Educational effectiveness is not yet validated
- Public deployment requires further verification
- Cross-platform compatibility is not yet verified

## Future Enhancements

- Larger Tamil handwriting dataset
- Improved multi-word recognition
- Tamil grammar and contextual correction
- Persistent student learning profiles
- Teacher analytics dashboard
- Mobile application
- Optimized model inference

## Developer

Bavana P G

B.Tech Information Technology

Sri Sairam Engineering College

AI & ML Internship Project

## Project Status

Experimental AI/ML research and educational prototype.

Version: 1.0
