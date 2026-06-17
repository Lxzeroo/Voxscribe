import logging
from typing import List, Dict, Any
import math
from datetime import timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SpeechStatistics:
    def __init__(self):
        """Initialize the speech statistics calculator."""
        pass

    def calculate(
        self,
        segments: List[Dict],
        audio_path: str,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Calculate speech statistics from transcript segments.

        Args:
            segments: List of transcript segments from segmentation
            audio_path: Path to the original audio file
            language: Language code of the transcript

        Returns:
            Dictionary containing various speech statistics
        """
        if not segments:
            return self._empty_stats()

        # Basic transcript statistics
        total_duration = segments[-1]["end"] if segments else 0
        total_words = sum(seg.get("word_count", 0) for seg in segments)

        # Collect all words for unique count
        all_words = []
        for segment in segments:
            text = segment.get("text", "")
            words = text.split()  # Simple split
            all_words.extend([w.lower().strip('.,!?;:') for w in words])

        unique_words = len(set(all_words)) if all_words else 0

        # Speaking speed (words per minute)
        wpm = (total_words / (total_duration / 60)) if total_duration > 0 else 0

        # Per-speaker statistics
        speaker_stats = {}
        for segment in segments:
            speaker = segment.get("speaker", "Unknown")
            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    "word_count": 0,
                    "duration": 0.0,
                    "segments": 0
                }

            speaker_stats[speaker]["word_count"] += segment.get("word_count", 0)
            speaker_stats[speaker]["duration"] += segment.get("duration", 0)
            speaker_stats[speaker]["segments"] += 1

        # Calculate speaking time per speaker and word rate
        speakers_time = {}
        speakers_words = {}
        for speaker, stats in speaker_stats.items():
            speakers_time[speaker] = stats["duration"]
            speakers_words[speaker] = stats["word_count"]

        # Number of speakers
        num_speakers = len(speaker_stats)

        # Additional metrics
        stats = {
            "duration": total_duration,
            "duration_formatted": str(timedelta(seconds=int(total_duration))),
            "word_count": total_words,
            "unique_words": unique_words,
            "wpm": round(wpm, 1),
            "num_speakers": num_speakers,
            "speakers_time": speakers_time,
            "speakers_words": speakers_words,
            "speaking_time_per_speaker": {
                speaker: round(duration, 1)
                for speaker, duration in speakers_time.items()
            },
            "word_count_per_speaker": speakers_words,
            "average_segment_length": sum(seg.get("duration", 0) for seg in segments) / len(segments) if segments else 0,
            "speech_rate": total_words / total_duration if total_duration > 0 else 0  # words per second
        }

        return stats

    def _empty_stats(self) -> Dict[str, Any]:
        """Return empty statistics."""
        return {
            "duration": 0,
            "duration_formatted": "0:00:00",
            "word_count": 0,
            "unique_words": 0,
            "wpm": 0,
            "num_speakers": 0,
            "speakers_time": {},
            "speakers_words": {},
            "speaking_time_per_speaker": {},
            "word_count_per_speaker": {},
            "average_segment_length": 0,
            "speech_rate": 0
        }