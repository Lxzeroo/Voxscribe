"""
Transcript Editor Module
Provides functions for editing transcripts and speaker names.
"""

import re
from typing import List, Dict, Tuple

def apply_speaker_rename(transcript: str, old_name: str, new_name: str) -> str:
    """
    Replace all occurrences of old speaker name with new name in transcript.

    Args:
        transcript: The transcript text
        old_name: The current speaker name (e.g., "Speaker 1")
        new_name: The new speaker name (e.g., "Affan")

    Returns:
        Updated transcript with speaker names replaced
    """
    # Replace exact matches of the speaker name (assuming format "Speaker X:" or just "Speaker X")
    # We'll replace the old_name wherever it appears as a speaker label
    pattern = re.compile(re.escape(old_name))
    return pattern.sub(new_name, transcript)

def apply_speaker_rename_to_segments(
    segments: List[Dict],
    old_name: str,
    new_name: str
) -> List[Dict]:
    """
    Apply speaker renaming to a list of transcript segments.

    Args:
        segments: List of transcript segments
        old_name: The current speaker name
        new_name: The new speaker name

    Returns:
        Updated list of segments with speaker names replaced
    """
    updated_segments = []
    for segment in segments:
        updated_segment = segment.copy()
        if "speaker" in segment and segment["speaker"] == old_name:
            updated_segment["speaker"] = new_name
        # Also update speaker in text if it appears there
        if "text" in segment:
            updated_segment["text"] = apply_speaker_rename(segment["text"], old_name, new_name)
        updated_segments.append(updated_segment)
    return updated_segments

def apply_text_edit(current_text: str, new_text: str) -> str:
    """
    Apply a text edit (replace entire text).

    Args:
        current_text: Current transcript text
        new_text: New transcript text to replace with

    Returns:
        New transcript text
    """
    return new_text

def extract_speaker_labels(transcript: str) -> List[str]:
    """
    Extract unique speaker labels from transcript.
    Assumes speaker labels appear at the start of lines followed by a colon.

    Args:
        transcript: The transcript text

    Returns:
        List of unique speaker labels found
    """
    # Pattern to match speaker labels at start of lines
    pattern = r'^\s*([^:\n]+):'
    matches = re.findall(pattern, transcript, re.MULTILINE)
    # Clean up matches
    speakers = [match.strip() for match in matches if match.strip()]
    return list(set(speakers))

def format_transcript_for_display(
    segments: List[Dict],
    speaker_map: Dict[str, str] = None
) -> str:
    """
    Format transcript segments for display with speaker labels.

    Args:
        segments: List of transcript segments
        speaker_map: Mapping from original speaker names to display names

    Returns:
        Formatted transcript string
    """
    if speaker_map is None:
        speaker_map = {}

    lines = []
    for segment in segments:
        speaker = segment.get("speaker", "Unknown")
        display_name = speaker_map.get(speaker, speaker)
        text = segment.get("text", "").strip()
        if text:
            lines.append(f"**{display_name}:** {text}")

    return "\n\n".join(lines)