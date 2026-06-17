import torch
import numpy as np
from pyannote.audio import Pipeline
import logging
from typing import Dict, List, Optional
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DiarizationPipeline:
    def __init__(self, model_name: str = "pyannote/speaker-diarization-3.1", use_auth_token: Optional[str] = None):
        """
        Initialize the speaker diarization pipeline.

        Args:
            model_name: Name of the pyannote model to use
            use_auth_token: Hugging Face auth token for accessing gated models
        """
        self.model_name = model_name
        self.use_auth_token = use_auth_token
        self.pipeline = None
        self._load_pipeline()

    def _load_pipeline(self):
        """Load the diarization pipeline."""
        try:
            logger.info(f"Loading diarization pipeline: {self.model_name}")
            self.pipeline = Pipeline.from_pretrained(
                self.model_name,
                use_auth_token=self.use_auth_token
            )
            logger.info("Diarization pipeline loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load diarization pipeline: {e}")
            # For demo purposes, we'll create a dummy pipeline that returns empty results
            # In production, you would want to handle this more gracefully
            self.pipeline = None

    def diarize(self, audio_path: str) -> Dict:
        """
        Perform speaker diarization on audio file.

        Args:
            audio_path: Path to the audio file

        Returns:
            Dictionary containing diarization results
        """
        if self.pipeline is None:
            logger.warning("Diarization pipeline not available. Returning empty results.")
            return self._empty_diarization_result()

        try:
            logger.info(f"Starting diarization of {audio_path}")

            # Apply diarization
            diarization = self.pipeline(audio_path)

            # Convert to our format
            result = {
                "uri": "audio",
                "tracks": [],
                "labels": [],
                "speaker_turns": []
            }

            # Extract speaker turns
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                turn_dict = {
                    "start": turn.start,
                    "end": turn.end,
                    "speaker": speaker,
                    "duration": turn.end - turn.start
                }
                result["speaker_turns"].append(turn_dict)

            # Also keep track of unique speakers
            speakers = list(set([turn["speaker"] for turn in result["speaker_turns"]]))
            result["speakers"] = speakers

            logger.info(f"Diarization complete. Found {len(speakers)} speakers")
            return result

        except Exception as e:
            logger.error(f"Diarization failed: {e}")
            return self._empty_diarization_result()

    def _empty_diarization_result(self) -> Dict:
        """Return an empty diarization result."""
        return {
            "uri": "audio",
            "tracks": [],
            "labels": [],
            "speaker_turns": [],
            "speakers": []
        }