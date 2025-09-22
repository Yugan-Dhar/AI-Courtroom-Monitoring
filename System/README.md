# Legal AI Pipeline for Indian Proceedings

## Overview
This project implements a robust, modular pipeline for analyzing Indian legal proceedings using AI. The pipeline covers:
- **Speech-to-Text (STT):** Converts courtroom audio to diarized transcripts with speaker separation.
- **Summarization:** Generates both RR-based (Facts, Issues, Decision) and full-text summaries for legal transcripts using Llama 3 8B via Groq API.
- **Bias Detection:** Identifies and highlights potential bias in legal transcripts using advanced pattern matching and context-aware filtering.

## Modules
- `Speech_to_Text/speech_text.py`: Diarizes and transcribes audio files.
- `Summary/diarized_summarizer.py`: Chunks transcripts, generates summaries, and post-processes output for clarity.
- `Bias/refined_bias_detector.py`: Detects bias, filters false positives, and produces detailed bias reports.
- `main_pipeline.py`: Orchestrates the end-to-end workflow from audio to analysis.

## How to Run
1. **Prepare Audio Files:** Place legal audio files (e.g., `my_recording.wav`) in `Speech_to_Text/`.
2. **Run the Pipeline:**
   ```
   python main_pipeline.py Speech_to_Text/my_recording.wav
   ```
   - You will be prompted to map speaker labels interactively.
   - Outputs are saved in respective folders.

## Outputs
- **Transcripts:**
  - `Speech_to_Text/diarized_transcript_Audio3_mapped.txt` (speaker-mapped transcript)
- **Summaries:**
  - `Speech_to_Text/summaries_output.csv` (cleaned RR-based and full-text summaries)
- **Bias Reports:**
  - `Bias/bias_report.txt` (detailed bias detection report)

## Results & Evaluation
- **Summarization:**
  - RR-based summaries provide structured Facts, Issues, and Decision sections for each case.
  - Full-text summaries offer concise, readable overviews.
  - Summaries are post-processed for clarity and reduced redundancy.
- **Bias Detection:**
  - Reports highlight biased speech, speaker, type, severity, and recommendations.
  - Neutral and professional proceedings are correctly identified as bias-free.
- **STT Evaluation:**
  - Qualitative review shows strong performance in capturing legal arguments and speaker turns.
  - Quantitative metrics (WER, SER, DER) can be computed if ground-truth transcripts are available.

## Customization
- Prompts for summarization and bias detection can be easily modified in the respective scripts.
- Post-processing functions ensure clean, standardized outputs.

## Example Results
- See `summaries_output.csv` for sample summaries.
- See `bias_report.txt` for a sample bias report.

## Requirements
- Python 3.8+
- `openai`, `pandas`, `jiwer`, `nltk` (see requirements.txt)

