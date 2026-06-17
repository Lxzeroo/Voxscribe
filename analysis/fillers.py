import json
import os
import re
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FillerAnalyzer:
    def __init__(self, filler_words_path: str = "data/filler_words.json"):
        """
        Initialize the filler word analyzer.

        Args:
            filler_words_path: Path to JSON file containing filler words by language
        """
        self.filler_words_path = filler_words_path
        self.filler_dict = self._load_filler_words()

    def _load_filler_words(self) -> Dict[str, List[str]]:
        """Load filler words from JSON file."""
        default_fillers = {
            "en": ["um", "uh", "like", "actually", "basically", "you know"],
            "hi": ["मतलब", "तो", "अच्छा", "यार"],
            "kn": ["ಅಂದ repeating", "ಮತ್ತೆ", "ಅಲ್ವಾ", "ಹაcedes"],
            "es": ["pues", "bueno", "o sea"],
            "it": ["allora", "cioè", "ehm"],
            "pt": ["então", "tipo", "né"]
        }

        # Try to load from file, fallback to default
        if os.path.exists(self.filler_words_path):
            try:
                with open(self.filler_words_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load filler words from {self.filler_words_path}: {e}. Using defaults.")
                return default_fillers
        else:
            logger.warning(f"Filler words file not found at {self.filler_words_path}. Using defaults.")
            return default_fillers

    def analyze(self, segments: List[Dict]) -> Dict[str, Any]:
        """
        Analyze filler word usage in transcript segments.

        Args:
            segments: List of transcript segments from segmentation

        Returns:
            Dictionary containing filler analysis results
        """
        # Get language from first segment if available, default to English
        language = "en"  # Default
        # In a real implementation, we'd get this from the transcription result
        # For now, we'll assume we can get it from context or default

        # For simplicity, we'll analyze for all languages and let the caller filter
        # But we'll primarily use English as default
        filler_words = self.filler_dict.get("en", [])
        # Also add common fillers that might appear in any language
        filler_words.extend(["um", "uh", "er", "ah"])

        # Create regex pattern for word boundaries
        pattern = r'\b(' + '|'.join(re.escape(fw) for fw in filler_words) + r')\b'

        total_fillers = 0
        filler_counts = {}
        filler_positions = []

        for seg_idx, segment in enumerate(segments):
            text = segment.get("text", "")
            # Find all filler words in this segment
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            for match in matches:
                filler_word = match.group().lower()
                total_fillers += 1
                filler_counts[filler_word] = filler_counts.get(filler_word, 0) + 1
                # Store position (approximate)
                filler_positions.append({
                    "segment": seg_idx,
                    "word": filler_word,
                    "start": match.start(),
                    "end": match.end()
                })

        # Calculate percentage
        total_words = sum(seg.get("word_count", 0) for seg in segments)
        filler_percentage = (total_fillers / total_words * 100) if total_words > 0 else 0

        return {
            "total_count": total_fillers,
            "percentage": round(filler_percentage, 2),
            "filler_counts": dict(sorted(filler_counts.items(), key=lambda x: x[1], reverse=True)),
            "filler_positions": filler_positions
        }

    def get_filler_words_for_language(self, language_code: str) -> List[str]:
        """Get filler words for a specific language."""
        return self.filler_dict.get(language_code, [])