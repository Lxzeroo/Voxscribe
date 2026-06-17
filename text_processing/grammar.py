import re
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GrammarCorrector:
    def __init__(self):
        """Initialize the grammar corrector for light punctuation and capitalization."""
        # Common sentence endings
        self.sentence_endings = {'.', '!', '?'}
        # Abbreviations that might end with a period but are not sentence endings
        self.abbreviations = {
            'mr', 'mrs', 'dr', 'prof', 'sr', 'jr', 'vs', 'etc', 'eg', 'ie',
            'pt', 'ft', 'in', 'yd', 'mi', 'gal', 'lb', 'oz', 'ml', 'cl',
            'km', 'm', 'cm', 'mm', 'hr', 'min', 'sec', 'mon', 'tue', 'wed',
            'thu', 'fri', 'sat', 'sun', 'jan', 'feb', 'mar', 'apr', 'may',
            'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'
        }

    def light_punctuate(self, segments: List[Dict]) -> str:
        """
        Apply light punctuation and capitalization to transcript segments.
        Does not change wording, only improves formatting.

        Args:
            segments: List of transcript segments with text and timing

        Returns:
            Formatted transcript string
        """
        if not segments:
            return ""

        # Process each segment
        formatted_segments = []
        for segment in segments:
            text = segment.get("text", "")
            if not text:
                continue

            # Apply light punctuation and capitalization
            formatted_text = self._process_segment_text(text)
            formatted_segments.append(formatted_text)

        # Join segments with spaces (they already have internal spacing)
        full_text = " ".join(formatted_segments)

        # Final cleanup
        full_text = self._final_cleanup(full_text)

        return full_text

    def _process_segment_text(self, text: str) -> str:
        """Process a single segment of text."""
        if not text:
            return ""

        # 1. Handle quotes and brackets (keep as is, but ensure spacing)
        text = re.sub(r'\s*([\'\"\(\{\[])\s*', r'\1', text)  # Open brackets/quotes
        text = re.sub(r'\s*([\'\"\)\}\]])\s*', r'\1', text)  # Close brackets/quotes

        # 2. Ensure proper spacing around punctuation
        # Add space after commas, periods, etc. if missing and followed by a letter
        text = re.sub(r'([,.!?;:])([A-Za-z])', r'\1 \2', text)

        # 3. Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)

        # 4. Capitalization
        # Capitalize first character of the segment
        if text:
            text = text[0].upper() + text[1:]

        # Capitalize pronoun "I" (standalone)
        text = re.sub(r'\bi\b', 'I', text)

        # 5. Capitalize first letter after sentence endings
        # We'll do this per segment, but ideally across segments
        # For now, we'll do a simple pass
        text = self._capitalize_after_sentence_endings(text)

        return text.strip()

    def _capitalize_after_sentence_endings(self, text: str) -> str:
        """Capitalize letters following sentence endings."""
        # Pattern: sentence ending followed by optional quotes/spaces and a letter
        def capitalize_match(match):
            # Group 1 is the punctuation and any following quotes/spaces
            # Group 2 is the letter to capitalize
            return match.group(1) + match.group(2).upper()

        # Look for ., !, ? followed by quotes or spaces and then a letter
        pattern = r'([.!?][\'\"\)\]]*\s*)([a-z])'
        text = re.sub(pattern, capitalize_match, text)

        return text

    def _final_cleanup(self, text: str) -> str:
        """Final cleanup of the entire transcript."""
        # Ensure no space before punctuation
        text = re.sub(r'\s+([,.!?;:])', r'\1', text)
        # Ensure proper spacing after punctuation (already done in process, but do again)
        text = re.sub(r'([,.!?;:])([A-Za-z])', r'\1 \2', text)
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        # Ensure transcript starts with capital letter
        if text and text[0].isalpha():
            text = text[0].upper() + text[1:]
        return text.strip()

    def correct_grammar(self, text: str) -> str:
        """
        More thorough grammar correction (for clean transcript).
        This would use language-tool-python or similar, but we'll implement
        a basic version that doesn't change meaning.

        For the clean transcript, we want to:
        - Remove fillers and repetitions (handled elsewhere)
        - Improve grammar and sentence structure
        - But do not significantly change meaning

        We'll delegate the actual cleaning to TranscriptCleaner and use this
        for light touch-ups.
        """
        # For now, just apply light punctuation
        return self.light_punctuate([{"text": text}])