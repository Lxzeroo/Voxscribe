import re
from typing import List, Dict, Any, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def segment_transcript(
    transcript_result: Dict,
    diarization_result: Dict,
    noise_events: List[Dict],
    overlap_events: List[Dict],
    max_segment_length: float = 9.0
) -> List[Dict]:
    """
    Segment the transcript into readable chunks based on:
    - Maximum segment length (9 seconds)
    - Speaker changes
    - Natural pauses (sentence endings)
    - Noise events
    - Overlap events

    Args:
        transcript_result: Output from transcriber
        diarization_result: Output from diarization
        noise_events: List of noise events from noise detection
        overlap_events: List of overlap events from overlap detection
        max_segment_length: Maximum length of a segment in seconds

    Returns:
        List of segments, each containing text, speaker, start, end, and metadata
    """
    logger.info("Starting transcript segmentation")

    # Get word-level timestamps from transcript
    words = []
    for segment in transcript_result.get("segments", []):
        for word_info in segment.get("words", []):
            words.append({
                "word": word_info["word"].strip(),
                "start": word_info["start"],
                "end": word_info["end"],
                "probability": word_info.get("probability", 0.0)
            })

    if not words:
        logger.warning("No words found in transcript")
        return []

    # Get speaker information for each word
    words_with_speaker = assign_speakers_to_words(words, diarization_result)

    # Get noise and overlap timestamps for splitting
    noise_times = [event.get("timestamp", 0) for event in noise_events if "timestamp" in event]
    overlap_times = []
    for event in overlap_events:
        if "start" in event and "end" in event:
            overlap_times.append(event["start"])
            overlap_times.append(event["end"])

    # Combine all split points
    split_points = set()
    split_points.update(noise_times)
    split_points.update(overlap_times)

    # Add sentence endings (simple punctuation based)
    sentence_end_times = detect_sentence_endings(words_with_speaker)
    split_points.update(sentence_end_times)

    # Sort split points
    split_points = sorted(list(split_points))

    # Create segments
    segments = []
    current_segment = {
        "words": [],
        "start": None,
        "end": None,
        "speaker": None,
        "text": ""
    }

    for i, word_info in enumerate(words_with_speaker):
        word_start = word_info["start"]
        word_end = word_info["end"]

        # Initialize segment if needed
        if current_segment["start"] is None:
            current_segment["start"] = word_start
            current_segment["speaker"] = word_info["speaker"]

        # Check if we need to split before this word
        should_split = False

        # Check max length
        if current_segment["end"] is not None and (word_start - current_segment["start"]) > max_segment_length:
            should_split = True

        # Check speaker change
        if word_info["speaker"] != current_segment["speaker"]:
            should_split = True

        # Check if we're at a split point (noise, overlap, sentence end)
        if any(abs(word_start - sp) < 0.1 for sp in split_points):  # Within 100ms
            should_split = True

        # If we should split, finalize current segment and start new one
        if should_split and current_segment["words"]:
            finalize_segment(current_segment, segments)
            current_segment = {
                "words": [],
                "start": word_start,
                "end": None,
                "speaker": word_info["speaker"],
                "text": ""
            }

        # Add word to current segment
        current_segment["words"].append(word_info)
        current_segment["end"] = word_end

        # Build text incrementally
        if current_segment["text"]:
            current_segment["text"] += " " + word_info["word"]
        else:
            current_segment["text"] = word_info["word"]

    # Finalize last segment
    if current_segment["words"]:
        finalize_segment(current_segment, segments)

    # Post-process: merge very short segments
    segments = merge_short_segments(segments, min_duration=1.5)

    logger.info(f"Segmentation complete. Created {len(segments)} segments")
    return segments

def assign_speakers_to_words(words: List[Dict], diarization_result: Dict) -> List[Dict]:
    """Assign speaker labels to each word based on diarization."""
    speaker_turns = diarization_result.get("speaker_turns", [])
    if not speaker_turns:
        # If no diarization, assign all to Speaker 1
        for word in words:
            word["speaker"] = "Speaker 1"
        return words

    for word in words:
        word_start = word["start"]
        word_end = word["end"]
        word_mid = (word_start + word_end) / 2

        # Find which speaker turn contains this word
        assigned_speaker = "Speaker 1"  # Default
        for turn in speaker_turns:
            if turn["start"] <= word_mid <= turn["end"]:
                assigned_speaker = turn["speaker"]
                break
        word["speaker"] = assigned_speaker

    return words

def detect_sentence_endings(words: List[Dict]) -> List[float]:
    """Detect likely sentence endings based on punctuation and pauses."""
    sentence_ends = []
    punctuation = {'.', '!', '?', ';'}

    for i, word_info in enumerate(words[:-1]):
        word = word_info["word"]
        # Check if word ends with sentence punctuation
        if any(word.endswith(p) for p in punctuation):
            # Also check if there's a pause after this word
            if i < len(words) - 1:
                next_word = words[i + 1]
                pause = next_word["start"] - word_info["end"]
                if pause > 0.3:  # More than 300ms pause
                    sentence_ends.append(word_info["end"])

    return sentence_ends

def finalize_segment(segment: Dict, segments: List[Dict]):
    """Finalize a segment and add it to the segments list."""
    if not segment["words"]:
        return

    # Rebuild text from words (ensuring proper spacing)
    text_parts = [w["word"] for w in segment["words"]]
    text = " ".join(text_parts)

    # Clean up extra spaces
    text = re.sub(r'\s+', ' ', text).strip()

    segment_dict = {
        "text": text,
        "speaker": segment["speaker"],
        "start": segment["start"],
        "end": segment["end"],
        "duration": segment["end"] - segment["start"],
        "word_count": len(segment["words"]),
        "words": segment["words"]
    }
    segments.append(segment_dict)

def merge_short_segments(segments: List[Dict], min_duration: float = 1.5) -> List[Dict]:
    """Merge segments that are too short with adjacent segments."""
    if len(segments) <= 1:
        return segments

    merged = []
    i = 0
    while i < len(segments):
        current = segments[i]
        # If current segment is too short and not the last segment, try to merge with next
        if current["duration"] < min_duration and i < len(segments) - 1:
            next_seg = segments[i + 1]
            # Merge with next segment
            merged_segment = {
                "text": current["text"] + " " + next_seg["text"],
                "speaker": current["speaker"] if current["speaker"] == next_seg["speaker"] else "Speaker+",
                "start": current["start"],
                "end": next_seg["end"],
                "duration": next_seg["end"] - current["start"],
                "word_count": current["word_count"] + next_seg["word_count"],
                "words": current["words"] + next_seg["words"]
            }
            merged.append(merged_segment)
            i += 2  # Skip both segments
        else:
            merged.append(current)
            i += 1

    return merged