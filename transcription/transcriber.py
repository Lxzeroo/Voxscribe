import os
import torch
from faster_whisper import WhisperModel
import logging
from typing import Dict, List, Optional, Union
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Transcriber:
    def __init__(self, model_size: str = "base", device: str = "auto", compute_type: str = "int8"):
        """
        Initialize the Whisper transcription model.

        Args:
            model_size: Size of the Whisper model (tiny, base, small, medium, large-v2, large-v3)
            device: Device to run on (auto, cuda, cpu)
            compute_type: Compute type for quantization (int8, int8_float16, float16, float32)
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> Dict:
        """
        Transcribe audio file using Whisper.

        Args:
            audio_path: Path to the audio file
            language: Language code (None for auto-detect)

        Returns:
            Dictionary containing transcription results with segments and language
        """
        try:
            logger.info(f"Starting transcription of {audio_path}")

            # Set language parameter
            language_param = None if language == "auto" or language is None else language

            # Transcribe
            segments, info = self.model.transcribe(
                audio_path,
                language=language_param,
                task="transcribe",
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
                word_timestamps=True,
                without_timestamps=False
            )

            # Convert segments to list of dictionaries
            segment_list = []
            for segment in segments:
                segment_dict = {
                    "id": segment.id,
                    "seek": segment.seek,
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "tokens": segment.tokens,
                    "temperature": segment.temperature,
                    "avg_logprob": segment.avg_logprob,
                    "compression_ratio": segment.compression_ratio,
                    "no_speech_prob": segment.no_speech_prob,
                    "words": [
                        {
                            "word": word.word,
                            "start": word.start,
                            "end": word.end,
                            "probability": word.probability
                        }
                        for word in segment.words
                    ] if segment.words else []
                }
                segment_list.append(segment_dict)

            result = {
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
                "text": " ".join([seg.text for seg in segments]),
                "segments": segment_list
            }

            logger.info(f"Transcription complete. Detected language: {info.language} (probability: {info.language_probability:.2f})")
            return result

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise