"""
DOCX Generator for Voxscribe AI reports
Uses python-docx to create Word documents.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxp.shared import OxmlElement, qn
from typing import List, Dict, Any
from datetime import datetime
import io

class DOCXGenerator:
    def __init__(self):
        """Initialize the DOCX generator."""
        pass

    def _add_heading(self, document, text, level=1):
        """Add a heading to the document."""
        heading = document.add_heading(text, level)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return heading

    def _add_paragraph(self, document, text, style=None, bold=False):
        """Add a paragraph to the document."""
        p = document.add_paragraph()
        if style:
            p.style = style
        run = p.add_run(text)
        if bold:
            run.bold = True
        return p

    def _add_table(self, document, data, headers=None):
        """Add a table to the document."""
        table = document.add_table(rows=1 if headers else 0, cols=len(data[0]) if data else 0)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = 'Table Grid'

        if headers:
            header_cells = table.rows[0].cells
            for i, header in enumerate(headers):
                header_cells[i].text = header
                header_cells[i].paragraphs[0].runs[0].bold = True

        start_row = 1 if headers else 0
        for i, row_data in enumerate(data[start_row:], start=start_row):
            row_cells = table.rows[i].cells
            for j, cell_data in enumerate(row_data):
                row_cells[j].text = str(cell_data)

        return table

    def generate(
        self,
        raw_transcript: str,
        clean_transcript: str,
        statistics: Dict[str, Any],
        filler_analysis: Dict[str, Any],
        repetition_analysis: Dict[str, Any],
        summaries: Dict[str, str],
        language: str,
        speakers: Dict[str, str],
        noise_events: List[Dict],
        overlap_events: List[Dict],
        filename: str
    ) -> bytes:
        """
        Generate a DOCX report.

        Args:
            raw_transcript: Raw transcript text
            clean_transcript: Clean transcript text
            statistics: Speech statistics dictionary
            filler_analysis: Filler analysis dictionary
            repetition_analysis: Repetition analysis dictionary
            summaries: Dictionary containing short, detailed, and key points summaries
            language: Detected language code
            speakers: Dictionary mapping speaker IDs to names
            noise_events: List of noise events
            overlap_events: List of overlap events
            filename: Original audio filename

        Returns:
            DOCX file as bytes
        """
        document = Document()
        buffer = io.BytesIO()

        # Set document properties
        document.core_properties.title = "Voxscribe AI Transcription Report"
        document.core_properties.subject = "Transcription Report"
        document.core_properties.created = datetime.now()

        # Title
        title = document.add_heading('Voxscribe AI Transcription Report', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # File info
        self._add_paragraph(document, "File Information", style='Heading2')
        file_table = self._add_table(
            document,
            [
                ["Filename:", filename],
                ["Processing Date:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
                ["Detected Language:", language.upper() if language else "Unknown"]
            ]
        )
        # Make first column bold
        for row in file_table.rows:
            row.cells[0].paragraphs[0].runs[0].bold = True

        document.add_paragraph()  # Space

        # Speech Statistics
        self._add_paragraph(document, "Speech Statistics", style='Heading2')
        stats_data = [
            ["Duration:", f"{statistics.get('duration', 0):.1f} seconds ({statistics.get('duration_formatted', '0:00:00')})"],
            ["Word Count:", f"{statistics.get('word_count', 0):,}"],
            ["Unique Words:", f"{statistics.get('unique_words', 0):,}"],
            ["Speaking Speed:", f"{statistics.get('wpm', 0):.1f} WPM"],
            ["Number of Speakers:", str(statistics.get('num_speakers', 0))]
        ]
        stats_table = self._add_table(document, stats_data)
        for row in stats_table.rows:
            row.cells[0].paragraphs[0].runs[0].bold = True

        document.add_paragraph()  # Space

        # Speaker Statistics
        if statistics.get('speakers_time'):
            self._add_paragraph(document, "Speaker Statistics", style='Heading2')
            speaker_data = [["Speaker", "Time", "Time (%)", "Word Count", "Word (%)"]]
            total_time = statistics.get('duration', 1)
            total_words = statistics.get('word_count', 1)
            for speaker_id, time in statistics['speakers_time'].items():
                speaker_name = speakers.get(speaker_id, speaker_id)
                word_count = statistics['speakers_words'].get(speaker_id, 0)
                time_pct = (time / total_time) * 100 if total_time > 0 else 0
                word_pct = (word_count / total_words) * 100 if total_words > 0 else 0
                speaker_data.append([
                    speaker_name,
                    f"{time:.1f}s",
                    f"{time_pct:.1f}%",
                    f"{word_count:,}",
                    f"{word_pct:.1f}%"
                ])
            speaker_table = self._add_table(document, speaker_data)
            # Header row bold
            for cell in speaker_table.rows[0].cells:
                cell.paragraphs[0].runs[0].bold = True

        document.add_paragraph()  # Space

        # Noise Events
        self._add_paragraph(document, "Noise Events Detected", style='Heading2')
        if noise_events:
            noise_data = [["Start Time", "End Time", "Duration", "Type"]]
            for event in noise_events:
                start = str(timedelta(seconds=int(event.get('start', 0))))
                end = str(timedelta(seconds=int(event.get('end', 0))))
                duration = f"{event.get('duration', 0):.1f}s"
                event_type = event.get('type', 'NOISE')
                noise_data.append([start, end, duration, event_type])
            noise_table = self._add_table(document, noise_data)
            # Header row bold
            for cell in noise_table.rows[0].cells:
                cell.paragraphs[0].runs[0].bold = True
        else:
            self._add_paragraph(document, "No noise events detected.")

        document.add_paragraph()  # Space

        # Overlap Events
        self._add_paragraph(document, "Overlap Events", style='Heading2')
        if overlap_events:
            overlap_data = [["Start Time", "End Time", "Duration", "Overlapping Speakers"]]
            for event in overlap_events:
                start = str(timedelta(seconds=int(event.get('start', 0))))
                end = str(timedelta(seconds=int(event.get('end', 0))))
                duration = f"{event.get('duration', 0):.1f}s"
                speakers_str = ", ".join(event.get('speakers', []))
                overlap_data.append([start, end, duration, speakers_str])
            overlap_table = self._add_table(document, overlap_data)
            # Header row bold
            for cell in overlap_table.rows[0].cells:
                cell.paragraphs[0].runs[0].bold = True
        else:
            self._add_paragraph(document, "No overlap events detected.")

        document.add_paragraph()  # Space

        # Filler Analysis
        self._add_paragraph(document, "Filler Word Analysis", style='Heading2')
        filler_data = [["Filler Word", "Count", "Percentage"]]
        filler_counts = filler_analysis.get('filler_counts', {})
        total_fillers = filler_analysis.get('total_count', 0)
        for word, count in list(filler_counts.items())[:10]:  # Top 10
            pct = (count / total_fillers * 100) if total_fillers > 0 else 0
            filler_data.append([word, f"{count:,}", f"{pct:.1f}%"])
        filler_table = self._add_table(document, filler_data)
        # Header row bold
        for cell in filler_table.rows[0].cells:
            cell.paragraphs[0].runs[0].bold = True

        document.add_paragraph()  # Space

        # Repetition Analysis
        self._add_paragraph(document, "Repetition Analysis", style='Heading2')
        rep_data = [["Word/Phrase", "Count"]]
        word_counts = repetition_analysis.get('word_counts', {})
        for word, count in list(word_counts.items())[:10]:  # Top 10 words
            rep_data.append([word, f"{count:,}"])
        rep_data.append(["", ""])  # Spacer
        rep_data.append(["Top Phrases", ""])
        phrase_counts = repetition_analysis.get('phrase_counts', {})
        for phrase, count in list(phrase_counts.items())[:10]:  # Top 10 phrases
            rep_data.append([phrase, f"{count:,}"])
        rep_table = self._add_table(document, rep_data)
        # Header row bold
        for cell in rep_table.rows[0].cells:
            cell.paragraphs[0].runs[0].bold = True

        document.add_paragraph()  # Space

        # Summary
        self._add_paragraph(document, "AI-Generated Summary", style='Heading2')
        self._add_paragraph(document, "Short Summary", style='Heading3')
        self._add_paragraph(document, summaries.get('short', 'Not available'))
        document.add_paragraph()
        self._add_paragraph(document, "Detailed Summary", style='Heading3')
        self._add_paragraph(document, summaries.get('detailed', 'Not available'))
        document.add_paragraph()
        self._add_paragraph(document, "Key Points", style='Heading3')
        self._add_paragraph(document, summaries.get('key_points', 'Not available'))

        document.add_paragraph()  # Space

        # Transcripts
        self._add_paragraph(document, "Raw Transcript", style='Heading2')
        # Add raw transcript in a text box or use a monospace font
        p = self._add_paragraph(document, raw_transcript[:5000] + ("..." if len(raw_transcript) > 5000 else ""))
        # Try to set monospace font (not directly supported, we'll use a workaround)
        for run in p.runs:
            run.font.name = 'Courier New'
            run.font.size = Pt(9)

        document.add_paragraph()  # Space

        self._add_paragraph(document, "Clean Transcript", style='Heading2')
        p = self._add_paragraph(document, clean_transcript[:5000] + ("..." if len(clean_transcript) > 5000 else ""))
        for run in p.runs:
            run.font.name = 'Courier New'
            run.font.size = Pt(9)

        # Save to buffer
        document.save(buffer)
        docx_bytes = buffer.getvalue()
        buffer.close()

        return docx_bytes

# Helper function for timedelta string
from datetime import timedelta