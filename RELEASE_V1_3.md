# EzhuthuAI v1.3 Beta

## New features

- Adaptive paragraph segmentation
- Automatic ink-mode selection
- CRNN-BiLSTM and TrOCR hybrid recognition
- Word-level recognition
- Model disagreement review flags
- Editable transcription
- Confirmation before learning assessment
- Personalized PDF reports

## Verification

- 13 Python files passed syntax checks
- 23 automated smoke tests passed
- Six-line paragraph recognition executed successfully
- Four of six lines recognized exactly
- Initial assessment lock passed
- Simulated confirmed assessment passed
- PDF generation passed

## Development evaluation

Hybrid CER: 41.19% to 8.44%
Hybrid WER: 74.51% to 47.06%
Hybrid GER: 47.13% to 10.73%

## Limitations

Development evaluation used four reused paragraph samples.
Fresh independent validation is required.
Model agreement is not calibrated confidence.
Human transcription confirmation remains necessary.
Interactive confirmation and live deployment
require browser verification.
