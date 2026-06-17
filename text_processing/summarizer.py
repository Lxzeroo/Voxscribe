import logging
from typing import List, Dict, Any
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Summarizer:
    def __init__(self, model_name: str = "sshleifer/distilbart-cnn-12-6"):
        """
        Initialize the summarizer with a pretrained model.

        Args:
            model_name: Name of the summarization model from Hugging Face
        """
        self.model_name = model_name
        self.summarizer = None
        self._load_summarizer()

    def _load_summarizer(self):
        """Load the summarization pipeline."""
        try:
            from transformers import pipeline
            logger.info(f"Loading summarization model: {self.model_name}")
            self.summarizer = pipeline(
                "summarization",
                model=self.model_name,
                tokenizer=self.model_name,
                framework="pt"
            )
            logger.info("Summarization model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load summarization model {self.model_name}: {e}")
            logger.info("Falling back to extractive summarizer")
            self.summarizer = None

    def generate(self, transcript: str, language: str = "en") -> Dict[str, str]:
        """
        Generate summaries from transcript.

        Args:
            transcript: Clean transcript text
            language: Language code (for future multilingual support)

        Returns:
            Dictionary containing short, detailed, and key points summaries
        """
        if not transcript or len(transcript.strip() < 50):
            return {
                "short": "Transcript too short to summarize.",
                "detailed": "Transcript too short to summarize.",
                "key_points": "Transcript too short to summarize."
            }

        # Try to use the abstractive summarizer if available
        if self.summarizer is not None:
            try:
                return self._generate_abstractive(transcript)
            except Exception as e:
                logger.error(f"Abstractive summarization failed: {e}")
                logger.info("Falling back to extractive summarizer")

        # Fallback to extractive summarization
        return self._generate_extractive(transcript)

    def _generate_abstractive(self, transcript: str) -> Dict[str, str]:
        """Generate summaries using the abstractive model."""
        # Truncate transcript if too long (model has token limits)
        max_chars = 3000  # Rough estimate for token limit
        if len(transcript) > max_chars:
            transcript = transcript[:max_chars] + "..."

        # Generate summary with different parameters
        # Short summary: 5-10 lines -> aim for 2-3 sentences
        short_summary = self.summarizer(
            transcript,
            max_length=100,
            min_length=30,
            do_sample=False
        )[0]['summary_text']

        # Detailed summary: paragraph-based -> aim for 4-6 sentences
        detailed_summary = self.summarizer(
            transcript,
            max_length=200,
            min_length=50,
            do_sample=False
        )[0]['summary_text']

        # Key points: extract bullet points from detailed summary or generate separately
        # We'll use the detailed summary and split into sentences, then bullet point
        key_points = self._extract_key_points(detailed_summary)

        return {
            "short": short_summary.strip(),
            "detailed": detailed_summary.strip(),
            "key_points": key_points.strip()
        }

    def _generate_extractive(self, transcript: str) -> Dict[str, str]:
        """Generate summaries using extractive method (fallback)."""
        # Split into sentences
        sentences = self._split_into_sentences(transcript)
        if len(sentences) < 3:
            return {
                "short": transcript,
                "detailed": transcript,
                "key_points": "- " + transcript.replace("\n", "\n- ")
            }

        # Score sentences by term frequency (simple TF-IDF like)
        word_frequencies = self._calculate_word_frequencies(sentences)
        sentence_scores = self._score_sentences(sentences, word_frequencies)

        # Get top sentences for different summary types
        # Short summary: top 2-3 sentences
        short_sentences = self._get_top_n_sentences(sentences, sentence_scores, 3)
        short_summary = " ".join(short_sentences)

        # Detailed summary: top 4-6 sentences
        detailed_sentences = self._get_top_n_sentences(sentences, sentence_scores, 5)
        detailed_summary = " ".join(detailed_sentences)

        # Key points: bullet points of top sentences
        key_point_sentences = self._get_top_n_sentences(sentences, sentence_scores, 5)
        key_points = "\n".join([f"- {sentence.strip()}" for sentence in key_point_sentences])

        return {
            "short": short_summary.strip(),
            "detailed": detailed_summary.strip(),
            "key_points": key_points.strip()
        }

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _calculate_word_frequencies(self, sentences: List[str]) -> Dict[str, float]:
        """Calculate word frequencies across sentences."""
        word_count = {}
        total_words = 0

        for sentence in sentences:
            words = re.findall(r'\b\w+\b', sentence.lower())
            for word in words:
                if len(word) > 1:  # Ignore single characters
                    word_count[word] = word_count.get(word, 0) + 1
                    total_words += 1

        # Convert to frequencies
        if total_words > 0:
            for word in word_count:
                word_count[word] = word_count[word] / total_words
        return word_count

    def _score_sentences(self, sentences: List[str], word_frequencies: Dict[str, float]) -> Dict[int, float]:
        """Score sentences based on word frequencies."""
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            words = re.findall(r'\b\w+\b', sentence.lower())
            score = 0
            word_count = 0
            for word in words:
                if len(word) > 1 and word in word_frequencies:
                    score += word_frequencies[word]
                    word_count += 1
            # Average score per word to avoid bias towards long sentences
            sentence_scores[i] = score / max(word_count, 1)
        return sentence_scores

    def _get_top_n_sentences(
        self,
        sentences: List[str],
        sentence_scores: Dict[int, float],
        n: int
    ) -> List[str]:
        """Get top n sentences by score."""
        sorted_indices = sorted(sentence_scores.keys(), key=lambda x: sentence_scores[x], reverse=True)
        top_indices = sorted_indices[:n]
        # Return in original order
        top_indices.sort()
        return [sentences[i] for i in top_indices]

    def _extract_key_points(self, text: str) -> str:
        """Extract key points from text as bullet points."""
        sentences = self._split_into_sentences(text)
        # Take top 3-5 sentences as key points
        if len(sentences) <= 3:
            key_sentences = sentences
        else:
            # Simple heuristic: take first, middle, and last sentences
            key_sentences = [
                sentences[0],
                sentences[len(sentences)//2],
                sentences[-1]
            ]
        # Format as bullet points
        return "\n".join([f"- {s.strip()}" for s in key_sentences if s.strip()])