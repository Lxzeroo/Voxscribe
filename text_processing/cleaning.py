import re
from typing import List, Dict, Any
import logging
from .grammar import GrammarCorrector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TranscriptCleaner:
    def __init__(self):
        """Initialize the transcript cleaner."""
        self.grammar_corrector = GrammarCorrector()
        # We'll create filler and repetition analyzers on demand to avoid circular dependencies
        # In practice, they would be passed in or created externally

    def clean(
        self,
        segments: List[Dict],
        filler_analyzer: Any = None,
        repetition_analyzer: Any = None
    ) -> str:
        """
        Clean transcript by removing fillers and excessive repetitions,
        and improving grammar and readability.

        Args:
            segments: List of transcript segments from segmentation
            filler_analyzer: FillerAnalyzer instance (optional)
            repetition_analyzer: RepetitionAnalyzer instance (optional)

        Returns:
            Cleaned transcript string
        """
        if not segments:
            return ""

        # Initialize analyzers if not provided
        if filler_analyzer is None:
            from analysis.fillers import FillerAnalyzer
            filler_analyzer = FillerAnalyzer()
        if repetition_analyzer is None:
            from analysis.repetition import RepetitionAnalyzer
            repetition_analyzer = RepetitionAnalyzer()

        cleaned_segments = []
        for segment in segments:
            text = segment.get("text", "")
            if not text:
                cleaned_segments.append("")
                continue

            # Step 1: Remove filler words
            text_no_fillers = self._remove_fillers(text, filler_analyzer)

            # Step 2: Remove excessive repetitions
            text_no_excess_reps = self._remove_excessive_repetitions(text_no_fillers, repetition_analyzer)

            # Step 3: Apply light punctuation and capitalization
            cleaned_text = self.grammar_corrector.light_punctuate([{"text": text_no_excess_reps}])[0]["text"] if isinstance(self.grammar_corrector.light_punctuate([{"text": text_no_excess_reps}]), list) else self.grammar_corrector.light_punctuate([{"text": text_no_excess_reps}])

            cleaned_segments.append(cleaned_text)

        # Join cleaned segments
        cleaned_transcript = " ".join(cleaned_segments)

        # Final cleanup
        cleaned_transcript = re.sub(r'\s+', ' ', cleaned_transcript).strip()

        return cleaned_transcript

    def _remove_fillers(self, text: str, filler_analyzer: Any) -> str:
        """Remove filler words from text."""
        # Get filler words for English (default) - in practice, we'd detect language
        filler_words = filler_analyzer.get_filler_words_for_language("en")
        # Add common fillers that might be missing
        common_fillers = ["um", "uh", "er", "ah", "like", "you know"]
        all_fillers = set(filler_words + common_fillers)

        # Create pattern for word boundaries
        pattern = r'\b(' + '|'.join(re.escape(fw) for fw in all_fillers) + r')\b'

        # Remove fillers and clean up extra spaces
        text_no_fillers = re.sub(pattern, '', text, flags=re.IGNORECASE)
        # Clean up extra spaces that may have been created
        text_no_fillers = re.sub(r'\s+', ' ', text_no_fillers)
        # Remove spaces before punctuation
        text_no_fillers = re.sub(r'\s+([,.!?;:])', r'\1', text_no_fillers)

        return text_no_fillers.strip()

    def _remove_excessive_repetitions(self, text: str, repetition_analyzer: Any) -> str:
        """
        Remove excessive repetitions from text.
        Defines excessive as:
          - Same word repeated 3 or more times consecutively -> reduce to 2 occurrences
          - Same phrase (2-3 words) repeated 2 or more times consecutively -> keep only 1 occurrence
        """
        if not text:
            return text

        # Split into words preserving punctuation as separate tokens?
        # We'll split by whitespace and keep punctuation attached to words for simplicity
        words = text.split()
        if len(words) < 3:
            return text

        # Process for word repetitions
        i = 0
        while i < len(words) - 2:
            # Check if current word and next two are the same (ignoring punctuation)
            w1 = self._normalize_word(words[i])
            w2 = self._normalize_word(words[i+1])
            w3 = self._normalize_word(words[i+2])
            if w1 == w2 == w3 and w1.isalpha():
                # Found three consecutive same words
                # Remove the third one
                del words[i+2]
                # Don't increment i, check again from same position
            else:
                i += 1

        # Rejoin and check for phrase repetitions
        text_after_word = " ".join(words)

        # Now check for 2-word phrase repetitions
        # We'll do a simple pass: look for identical consecutive 2-word phrases
        words = text_after_word.split()
        if len(words) >= 4:
            i = 0
            while i < len(words) - 3:
                # Check if words[i:i+2] equals words[i+2:i+4]
                phrase1 = " ".join(words[i:i+2]).lower()
                phrase2 = " ".join(words[i+2:i+4]).lower()
                if phrase1 == phrase2 and phrase1.isalpha():  # Simple check
                    # Remove the second occurrence
                    del words[i+2:i+4]
                else:
                    i += 1

        # Rejoin and return
        cleaned_text = " ".join(words)

        # Final cleanup
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        cleaned_text = re.sub(r'\s+([,.!?;:])', r'\1', cleaned_text)

        return cleaned_text.strip()

    def _normalize_word(self, word: str) -> str:
        """Remove punctuation and convert to lowercase for comparison."""
        # Remove leading/trailing punctuation
        word = re.sub(r'^[^\w]+|[^\w]+$', '', word)
        return word.lower()