# Voxscribe AI

An intelligent multilingual transcription platform built with Streamlit and open-source AI models.

## Features

- 🎯 Accurate multilingual transcription (English, Hindi, Kannada, Spanish, Italian, Portuguese)
- 👥 Automatic speaker diarization and labeling
- 🔊 Overlap and noise event detection
- 📊 Comprehensive speech analytics and statistics
- 🧹 Filler word and repetition analysis
- 📝 AI-powered summarization
- ✏️ Interactive transcript editor
- 💾 Export to PDF, DOCX, TXT, and Markdown

## Supported Languages

- English (en)
- Hindi (hi)
- Kannada (kn)
- Spanish (es)
- Italian (it)
- Portuguese (pt)

The system automatically detects the language and supports code-switching.

## Installation

### Prerequisites

- Python 3.8 or higher
- Git (optional)

### Step-by-Step Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone https://github.com/yourusername/voxscribe-ai.git
   cd voxscribe-ai
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install PyTorch with CUDA support** (if you have a compatible GPU):
   ```bash
   # Check https://pytorch.org/get-started/locally/ for the correct command
   # Example for CUDA 11.8:
   # pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

   If you don't have a GPU, the CPU version will be installed automatically from requirements.txt.

5. **Accept Pyannote model terms** (required for speaker diarization):
   - Visit https://huggingface.co/pyannote/speaker-diarization-3.1
   - Accept the user conditions
   - Generate an access token from https://huggingface.co/settings/tokens
   - Set the token as an environment variable:
     ```bash
     export HF_TOKEN=your_huggingface_token
     ```
     Or create a `.env` file in the project root with:
     ```
     HF_TOKEN=your_huggingface_token
     ```

## Usage

### Running Locally

```bash
streamlit run app.py
```

### Uploading Audio

1. Click "Browse files" in the sidebar
2. Select an audio file (MP3, WAV, or M4A, max 100 MB)
3. Optionally select the language (leave on "Auto Detect" for automatic detection)
4. Click "Process Audio"

### Processing Steps

The system will automatically:
1. Transcribe the audio using Whisper
2. Perform speaker diarization
3. Detect noise events
4. Detect overlapping speech
5. Segment the transcript for readability
6. Generate raw and clean transcript versions
7. Calculate speech statistics
8. Analyze filler words and repetitions
9. Generate AI-powered summaries
10. Prepare the transcript for editing and export

### Exploring Results

Use the tabs to navigate:
- **Upload**: View file information and processing status
- **Raw Transcript**: See the original transcription with fillers and speech disfluencies
- **Clean Transcript**: View the edited version with fillers removed and grammar improved
- **Analytics**: Explore speech statistics, speaker data, filler analysis, and repetition analysis
- **Summary**: Read AI-generated short and detailed summaries, plus key points
- **Editor**: Rename speakers and edit transcripts
- **Export**: Download reports in PDF, DOCX, TXT, or Markdown format

## Deployment to Streamlit Community Cloud

1. Push your code to a GitHub repository
2. Go to https://share.streamlit.io/
3. Click "New app"
4. Select your repository, branch, and main file (`app.py`)
5. In "Advanced settings", add the environment variable:
   - Key: `HF_TOKEN`
   - Value: Your Hugging Face token (from step 5 of installation)
6. Click "Deploy!"

## Project Structure

```
voxscribe-ai/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── data/
│   └── filler_words.json     # Filler word dictionaries by language
├── transcription/
│   ├── transcriber.py        # Whisper-based transcription
│   ├── diarization.py        # Speaker diarization with pyannote.audio
│   └── segmentation.py       # Intelligent transcript segmentation
├── analysis/
│   ├── fillers.py            # Filler word detection and analysis
│   ├── repetition.py         # Word and phrase repetition analysis
│   ├── statistics.py         # Speech statistics calculation
│   ├── overlap_detector.py   # Overlapping speech detection
│   └── noise_detection.py    # Noise event detection
├── text_processing/
│   ├── grammar.py            # Light punctuation and capitalization
│   ├── cleaning.py           # Transcript cleaning (remove fillers, repetitions)
│   └── summarizer.py         # AI-powered summarization
├── editor/
│   └── transcript_editor.py  # Transcript editing utilities
├── export/
│   ├── pdf_generator.py      # PDF report generation
│   └── docx_generator.py     # DOCX report generation
└── .streamlit/
    └── config.toml           # Streamlit configuration (optional)
```

## How It Works

### Transcription

Uses [faster-whisper](https://github.com/SYSTRAN/faster-whisper) for efficient speech-to-text conversion with automatic language detection.

### Speaker Diarization

Employs [pyannote.audio](https://github.com/pyannote/pyannote-audio) to identify and label different speakers in the audio.

### Noise Detection

Implements energy-based voice activity detection to identify non-speech segments, labeled as `[NOISE]`.

### Overlap Detection

Identifies periods where multiple speakers talk simultaneously by analyzing speaker diarization results.

### Intelligent Segmentation

Splits the transcript into readable chunks (max 9 seconds) based on:
- Speaker changes
- Natural pauses (sentence boundaries)
- Noise events
- Overlap events

### Text Processing

- **Raw Transcript**: Applies light punctuation and capitalization保留原始 wording
- **Clean Transcript**: Removes filler words, excessive repetitions, and improves readability
- **Summarization**: Uses open-source Hugging Face models (distilbart-cnn-12-6) to generate summaries

### Export

Reports include:
- File information and detected language
- Speech statistics (duration, word count, speaking speed, etc.)
- Speaker statistics (time and word count per speaker)
- Noise and overlap event details
- Filler word analysis (top fillers and percentages)
- Repetition analysis (most repeated words and phrases)
- AI-generated summaries (short, detailed, and key points)
- Raw and clean transcript versions

## Customization

### Adding New Languages

To add support for additional languages:
1. Add the language code to the `language_options` dictionary in `app.py`
2. Add filler words for the language to `data/filler_words.json`
3. Ensure the Whisper model supports the language (most common languages are supported)

### Adjusting Segmentation Parameters

Modify `max_segment_length` in `transcription/segmentation.py` to change the maximum segment length.

### Changing Summarization Model

Change `model_name` in `text_processing/summarizer.py` to use a different Hugging Face summarization model.

## Notes

- All processing is done locally using open-source models
- No audio data leaves your computer except for the exported reports
- Processing time depends on audio length and hardware (GPU significantly speeds up transcription)
- For best results, use clear audio with minimal background noise
- The system works best with single-channel audio; stereo audio will be converted to mono

## Troubleshooting

### Common Issues

1. **Pyannote.audio model access error**
   - Solution: Make sure you've accepted the model conditions on Hugging Face and set your `HF_TOKEN` environment variable

2. **CUDA out of memory**
   - Solution: Reduce the Whisper model size in `transcriber.py` (use "tiny" or "base" instead of "small") or use CPU processing

3. **Slow processing on CPU**
   - Solution: Consider using a GPU or wait longer for processing to complete

4. **Missing dependencies**
   - Solution: Run `pip install -r requirements.txt` again

### Getting Help

If you encounter issues, please check:
1. The terminal output for error messages
2. The Streamlit app for warning messages
3. The GitHub issues page for this repository

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) for efficient transcription
- [pyannote.audio](https://github.com/pyannote/pyannote-audio) for speaker diarization
- [Hugging Face Transformers](https://huggingface.co/docs/transformers/index) for summarization models
- [Streamlit](https://streamlit.io/) for the web application framework