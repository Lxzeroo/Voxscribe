import numpy as np
import librosa
import logging
from typing import List, Dict, Any
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NoiseDetector:
    def __init__(self, energy_threshold: float = 0.01, min_duration: float = 0.1):
        """
        Initialize the noise detector.

        Args:
            energy_threshold: Energy threshold below which audio is considered noise (non-speech)
            min_duration: Minimum duration (in seconds) for a noise event to be detected
        """
        self.energy_threshold = energy_threshold
        self.min_duration = min_duration

    def detect(self, audio_path: str) -> List[Dict[str, Any]]:
        """
        Detect noise events in audio file using energy-based voice activity detection.

        Args:
            audio_path: Path to the audio file

        Returns:
            List of noise events, each with start, end, duration, and type (generic for now)
        """
        try:
            logger.info(f"Starting noise detection for {audio_path}")

            # Load audio file
            y, sr = librosa.load(audio_path, sr=None)

            # Calculate short-term energy
            frame_length = int(0.025 * sr)  # 25 ms frames
            hop_length = int(0.010 * sr)    # 10 ms hop
            energy = librosa.feature.rms(
                y=y,
                frame_length=frame_length,
                hop_length=hop_length
            )[0]

            # Convert frames to time
            frames = range(len(energy))
            t_frames = librosa.frames_to_time(frames, sr=sr, hop_length=hop_length)

            # Detect noise (energy below threshold)
            noise_mask = energy < self.energy_threshold

            # Find contiguous noise regions
            noise_events = self._find_contiguous_regions(
                t_frames, noise_mask, min_duration
            )

            # Convert to our format
            events = []
            for start, end in noise_events:
                # In a more advanced system, we would classify the noise type here
                # For now, we label as generic noise
                events.append({
                    "start": float(start),
                    "end": float(end),
                    "duration": float(end - start),
                    "type": "NOISE",  # Generic label
                    # Note: To detect specific types (cough, laughter, etc.),
                    # one would need to integrate a sound event classification model
                    # Examples:
                    #   - Use a pretrained model from Hugging Face audio classification
                    #   - Or use OpenSMILE features with a classifier
                })

            logger.info(f"Detected {len(events)} noise events")
            return events

        except Exception as e:
            logger.error(f"Noise detection failed: {e}")
            return []

    def _find_contiguous_regions(
        self,
        times: np.ndarray,
        mask: np.ndarray,
        min_duration: float
    ) -> List[Tuple[float, float]]:
        """
        Find contiguous regions where mask is True.

        Args:
            times: Array of time values for each frame
            mask: Boolean array indicating noise (True) vs speech (False)
            min_duration: Minimum duration for a region to be included

        Returns:
            List of (start, end) tuples for each noise region
        """
        regions = []
        i = 0
        while i < len(mask):
            if mask[i]:
                start_time = times[i]
                # Find end of contiguous region
                j = i
                while j < len(mask) and mask[j]:
                    j += 1
                end_time = times[j-1] if j > 0 else times[i]
                duration = end_time - start_time
                if duration >= min_duration:
                    regions.append((start_time, end_time))
                i = j
            else:
                i += 1
        return regions

    # Placeholder for advanced noise classification
    def _classify_noise_type(self, audio_segment: np.ndarray, sr: int) -> str:
        """
        Classify the type of noise in an audio segment.
        This is a placeholder - in production, integrate a sound event detection model.

        Args:
            audio_segment: Audio data of the noise event
            sr: Sample rate

        Returns:
            Noise type label (e.g., "COUGH", "LAUGHTER", etc.)
        """
        # TODO: Implement noise classification using a model
        # For example:
        #   1. Extract features (MFCC, spectrogram, etc.)
        #   2. Use a pretrained classifier (e.g., from Hugging Face)
        #   3. Return the predicted class
        return "NOISE"