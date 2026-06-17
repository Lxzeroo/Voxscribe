import re
from collections import Counter
from typing import List, Dict, Any, Tuple
import logging
import itertools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RepetitionAnalyzer:
    def __init__(self):
        """Initialize the repetition analyzer."""
        # Basic English stop words - in production, we'd use NLTK or similar
        self.stop_words = set([
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
            "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
            'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself', 'they', 'them',
            'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', "that'll",
            'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has',
            'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or',
            'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against',
            'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from',
            'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once',
            'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more',
            'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
            'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should', "should've",
            'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't",
            'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't",
            'isn', "isn't", 'ma', 'mden', "mden't", 'needn', "needn't", 'shan', "shan't", 'shouldn',
            "shouldn't", 'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"
        ])

    def analyze(self, segments: List[Dict]) -> Dict[str, Any]:
        """
        Analyze word and phrase repetition in transcript segments.

        Args:
            segments: List of transcript segments from segmentation

        Returns:
            Dictionary containing repetition analysis results
        """
        # Extract all words from segments
        all_words = []
        for segment in segments:
            text = segment.get("text", "")
            # Simple tokenization: split by non-alphanumeric and convert to lowercase
            words = re.findall(r'\b\w+\b', text.lower())
            all_words.extend(words)

        # Filter out stop words
        meaningful_words = [w for w in all_words if w not in self.stop_words and len(w) > 1]

        # Count word frequencies
        word_counter = Counter(meaningful_words)
        # Get top 20 repeated words
        top_words = word_counter.most_common(20)

        # Analyze phrases (2-3 words)
        phrase_counter = Counter()
        # Generate 2-word and 3-word phrases
        for i in range(len(meaningful_words) - 1):
            # 2-word phrase
            phrase2 = f"{meaningful_words[i]} {meaningful_words[i+1]}"
            phrase_counter[phrase2] += 1
            # 3-word phrase
            if i < len(meaningful_words) - 2:
                phrase3 = f"{meaningful_words[i]} {meaningful_words[i+1]} {meaningful_words[i+2]}"
                phrase_counter[phrase3] += 1

        # Get top 20 repeated phrases
        top_phrases = phrase_counter.most_common(20)

        return {
            "word_counts": dict(top_words),
            "phrase_counts": dict(top_phrases),
            "total_meaningful_words": len(meaningful_words),
            "unique_words": len(word_counter)
        }

    def get_repeated_words(self, segments: List[Dict], min_count: int = 2) -> List[Tuple[str, int]]:
        """Get list of words repeated at least min_count times."""
        all_words = []
        for segment in segments:
            text = segment.get("text", "")
            words = re.findall(r'\b\w+\b', text.lower())
            all_words.extend(words)

        meaningful_words = [w for w in all_words if w not in self.stop_words and len(w) > 1]
        word_counter = Counter(meaningful_words)
        return [(word, count) for word, count in word_counter.items() if count >= min_count]

    def get_repeated_phrases(self, segments: List[Dict], phrase_length: int = 2, min_count: int = 2) -> List[Tuple[str, int]]:
        """Get list of phrases repeated at least min_count times."""
        all_words = []
        for segment in segments:
            text = segment.get("text", "")
            words = re.findall(r'\b\w+\b', text.lower())
            all_words.extend(words)

        meaningful_words = [w for w in all_words if w not in self.stop_words and len(w) > 1]
        phrase_counter = Counter()

        for i in range(len(meaningful_words) - phrase_length + 1):
            phrase = " ".join(meaningful_words[i:i+phrase_length])
            phrase_counter[phrase] += 1

        return [(phrase, count) for phrase, count in phrase_counter.items() if count >= min_count]