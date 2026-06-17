"""
PDF Generator for Voxscribe AI reports
Uses reportlab to create PDF documents.
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from typing import List, Dict, Any
import io
from datetime import datetime

class PDFGenerator:
    def __init__(self, pagesize=letter):
        """
        Initialize the PDF generator.

        Args:
            pagesize: Page size (default: letter)
        """
        self.pagesize = pagesize
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))

        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        ))

        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=8,
            textColor=colors.darkgreen
        ))

        # Normal style
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6
        ))

        # Code style for transcripts
        self.styles.add(ParagraphStyle(
            name='CustomCode',
            parent=self.styles['Normal'],
            fontSize=9,
            fontName='Courier',
            leftIndent=10,
            rightIndent=10,
            spaceAfter=6,
            backColor=colors.lightgrey,
            borderColor=colors.grey,
            borderWidth=1,
            borderPadding=5
        ))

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
        Generate a PDF report.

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
            PDF file as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=self.pagesize)
        story = []

        # Title
        story.append(Paragraph("Voxscribe AI Transcription Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))

        # File info
        story.append(Paragraph("File Information", self.styles['CustomHeading']))
        file_data = [
            ["Filename:", filename],
            ["Processing Date:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["Detected Language:", language.upper() if language else "Unknown"]
        ]
        file_table = Table(file_data, colWidths=[2*inch, 4*inch])
        file_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(file_table)
        story.append(Spacer(1, 20))

        # Speech Statistics
        story.append(Paragraph("Speech Statistics", self.styles['CustomHeading']))
        stats_data = [
            ["Duration:", f"{statistics.get('duration', 0):.1f} seconds ({statistics.get('duration_formatted', '0:00:00')})"],
            ["Word Count:", f"{statistics.get('word_count', 0):,}"],
            ["Unique Words:", f"{statistics.get('unique_words', 0):,}"],
            ["Speaking Speed:", f"{statistics.get('wpm', 0):.1f} WPM"],
            ["Number of Speakers:", str(statistics.get('num_speakers', 0))]
        ]
        stats_table = Table(stats_data, colWidths=[2*inch, 4*inch])
        stats_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 20))

        # Speaker Statistics
        if statistics.get('speakers_time'):
            story.append(Paragraph("Speaker Statistics", self.styles['CustomHeading']))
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
            speaker_table = Table(speaker_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
            speaker_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(speaker_table)
            story.append(Spacer(1, 20))

        # Noise Events
        story.append(Paragraph("Noise Events Detected", self.styles['CustomHeading']))
        if noise_events:
            noise_data = [["Start Time", "End Time", "Duration", "Type"]]
            for event in noise_events:
                start = str(timedelta(seconds=int(event.get('start', 0))))
                end = str(timedelta(seconds=int(event.get('end', 0))))
                duration = f"{event.get('duration', 0):.1f}s"
                event_type = event.get('type', 'NOISE')
                noise_data.append([start, end, duration, event_type])
            noise_table = Table(noise_data, colWidths=[1.2*inch, 1.2*inch, 1*inch, 2*inch])
            noise_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(noise_table)
        else:
            story.append(Paragraph("No noise events detected.", self.styles['CustomNormal']))
        story.append(Spacer(1, 20))

        # Overlap Events
        story.append(Paragraph("Overlap Events", self.styles['CustomHeading']))
        if overlap_events:
            overlap_data = [["Start Time", "End Time", "Duration", "Overlapping Speakers"]]
            for event in overlap_events:
                start = str(timedelta(seconds=int(event.get('start', 0))))
                end = str(timedelta(seconds=int(event.get('end', 0))))
                duration = f"{event.get('duration', 0):.1f}s"
                speakers_str = ", ".join(event.get('speakers', []))
                overlap_data.append([start, end, duration, speakers_str])
            overlap_table = Table(overlap_data, colWidths=[1.2*inch, 1.2*inch, 1*inch, 2.5*inch])
            overlap_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(overlap_table)
        else:
            story.append(Paragraph("No overlap events detected.", self.styles['CustomNormal']))
        story.append(Spacer(1, 20))

        # Filler Analysis
        story.append(Paragraph("Filler Word Analysis", self.styles['CustomHeading']))
        filler_data = [["Filler Word", "Count", "Percentage"]]
        filler_counts = filler_analysis.get('filler_counts', {})
        total_fillers = filler_analysis.get('total_count', 0)
        for word, count in list(filler_counts.items())[:10]:  # Top 10
            pct = (count / total_fillers * 100) if total_fillers > 0 else 0
            filler_data.append([word, f"{count:,}", f"{pct:.1f}%"])
        filler_table = Table(filler_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        filler_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(filler_table)
        story.append(Spacer(1, 20))

        # Repetition Analysis
        story.append(Paragraph("Repetition Analysis", self.styles['CustomHeading']))
        rep_data = [["Word/Phrase", "Count"]]
        word_counts = repetition_analysis.get('word_counts', {})
        for word, count in list(word_counts.items())[:10]:  # Top 10 words
            rep_data.append([word, f"{count:,}"])
        rep_data.append(["", ""])  # Spacer
        rep_data.append(["Top Phrases", ""])
        phrase_counts = repetition_analysis.get('phrase_counts', {})
        for phrase, count in list(phrase_counts.items())[:10]:  # Top 10 phrases
            rep_data.append([phrase, f"{count:,}"])
        rep_table = Table(rep_data, colWidths=[3*inch, 2*inch])
        rep_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(rep_table)
        story.append(Spacer(1, 20))

        # Summary
        story.append(Paragraph("AI-Generated Summary", self.styles['CustomHeading']))
        story.append(Paragraph("Short Summary", self.styles['CustomSubheading']))
        story.append(Paragraph(summaries.get('short', 'Not available'), self.styles['CustomNormal']))
        story.append(Spacer(1, 12))
        story.append(Paragraph("Detailed Summary", self.styles['CustomSubheading']))
        story.append(Paragraph(summaries.get('detailed', 'Not available'), self.styles['CustomNormal']))
        story.append(Spacer(1, 12))
        story.append(Paragraph("Key Points", self.styles['CustomSubheading']))
        story.append(Paragraph(summaries.get('key_points', 'Not available'), self.styles['CustomNormal']))
        story.append(Spacer(1, 20))

        # Transcripts
        story.append(Paragraph("Raw Transcript", self.styles['CustomHeading']))
        story.append(Paragraph(raw_transcript[:5000] + ("..." if len(raw_transcript) > 5000 else ""), self.styles['CustomCode']))
        story.append(Spacer(1, 20))
        story.append(Paragraph("Clean Transcript", self.styles['CustomHeading']))
        story.append(Paragraph(clean_transcript[:5000] + ("..." if len(clean_transcript) > 5000 else ""), self.styles['CustomCode']))

        # Build PDF
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes

# Helper function for timedelta string
from datetime import timedelta