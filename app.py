import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import timedelta
import base64
from io import BytesIO

# Import custom modules
from transcription.transcriber import Transcriber
from transcription.diarization import DiarizationPipeline
from transcription.segmentation import segment_transcript
from analysis.fillers import FillerAnalyzer
from analysis.repetition import RepetitionAnalyzer
from analysis.statistics import SpeechStatistics
from analysis.overlap_detector import OverlapDetector
from analysis.noise_detection import NoiseDetector
from text_processing.grammar import GrammarCorrector
from text_processing.cleaning import TranscriptCleaner
from text_processing.summarizer import Summarizer
from editor.transcript_editor import TranscriptEditor
from export.pdf_generator import PDFGenerator
from export.docx_generator import DOCXGenerator

# Initialize session state
if 'transcript_data' not in st.session_state:
    st.session_state.transcript_data = None
if 'raw_transcript' not in st.session_state:
    st.session_state.raw_transcript = None
if 'clean_transcript' not in st.session_state:
    st.session_state.clean_transcript = None
if 'edited_raw' not in st.session_state:
    st.session_state.edited_raw = None
if 'edited_clean' not in st.session_state:
    st.session_state.edited_clean = None
if 'speakers' not in st.session_state:
    st.session_state.speakers = {}
if 'language' not in st.session_state:
    st.session_state.language = None
if 'audio_file' not in st.session_state:
    st.session_state.audio_file = None
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False

def main():
    st.set_page_config(
        page_title="Voxscribe AI",
        page_icon="🎙️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🎙️ Voxscribe AI")
    st.markdown("### Intelligent Multilingual Transcription Platform")

    # Sidebar for file upload and settings
    with st.sidebar:
        st.header("Upload Audio")
        uploaded_file = st.file_uploader(
            "Choose an audio file",
            type=['mp3', 'wav', 'm4a'],
            help="Maximum file size: 100 MB"
        )

        if uploaded_file is not None:
            # Check file size
            file_size = len(uploaded_file.getvalue()) / (1024 * 1024)  # MB
            if file_size > 100:
                st.error("File size exceeds 100 MB limit")
                return

            st.session_state.audio_file = uploaded_file
            st.success(f"File uploaded: {uploaded_file.name} ({file_size:.2f} MB)")

        st.divider()
        st.header("Settings")
        language_options = {
            "auto": "Auto Detect",
            "en": "English",
            "hi": "Hindi",
            "kn": "Kannada",
            "es": "Spanish",
            "it": "Italian",
            "pt": "Portuguese"
        }
        selected_language = st.selectbox(
            "Language (Optional)",
            options=list(language_options.keys()),
            format_func=lambda x: language_options[x],
            index=0
        )

        if st.button("Process Audio", type="primary"):
            if uploaded_file is None:
                st.error("Please upload an audio file first")
                return

            with st.spinner("Processing audio... This may take several minutes..."):
                process_audio(uploaded_file, selected_language)

    # Main content area with tabs
    if st.session_state.processing_complete and st.session_state.transcript_data is not None:
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📤 Upload",
            "📄 Raw Transcript",
            "🧼 Clean Transcript",
            "📊 Analytics",
            "📝 Summary",
            "✏️ Editor",
            "💾 Export"
        ])

        with tab1:
            show_upload_tab()

        with tab2:
            show_raw_transcript_tab()

        with tab3:
            show_clean_transcript_tab()

        with tab4:
            show_analytics_tab()

        with tab5:
            show_summary_tab()

        with tab6:
            show_editor_tab()

        with tab7:
            show_export_tab()
    else:
        # Show upload instructions when no file processed
        show_upload_instructions()

def process_audio(uploaded_file, language_setting):
    """Process the uploaded audio file through the entire pipeline."""
    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            audio_path = tmp_file.name

        # Step 1: Transcription
        st.info("Step 1/7: Transcribing audio...")
        transcriber = Transcriber()
        transcript_result = transcriber.transcribe(audio_path, language_setting)

        # Step 2: Speaker Diarization
        st.info("Step 2/7: Performing speaker diarization...")
        diarization = DiarizationPipeline()
        diarization_result = diarization.diarize(audio_path)

        # Step 3: Noise Detection
        st.info("Step 3/7: Detecting noise events...")
        noise_detector = NoiseDetector()
        noise_events = noise_detector.detect(audio_path)

        # Step 4: Overlap Detection
        st.info("Step 4/7: Detecting overlapping speech...")
        overlap_detector = OverlapDetector()
        overlap_events = overlap_detector.detect(audio_path)

        # Step 5: Segmentation
        st.info("Step 5/7: Segmenting transcript...")
        segments = segment_transcript(
            transcript_result,
            diarization_result,
            noise_events,
            overlap_events
        )

        # Step 6: Text Processing
        st.info("Step 6/7: Processing text...")
        # Raw transcript (with light punctuation correction)
        grammar_corrector = GrammarCorrector()
        raw_transcript = grammar_corrector.light_punctuate(segments)

        # Clean transcript (remove fillers, repetitions, improve grammar)
        filler_analyzer = FillerAnalyzer()
        repetition_analyzer = RepetitionAnalyzer()
        transcript_cleaner = TranscriptCleaner()

        clean_transcript = transcript_cleaner.clean(
            segments,
            filler_analyzer,
            repetition_analyzer
        )

        # Step 7: Analysis
        st.info("Step 7/7: Generating analytics and summaries...")
        # Language detection
        language = transcript_result.get('language', 'unknown')
        st.session_state.language = language

        # Statistics
        stats_calculator = SpeechStatistics()
        statistics = stats_calculator.calculate(
            segments,
            audio_path,
            st.session_state.language
        )

        # Filler analysis
        filler_analysis = filler_analyzer.analyze(segments)

        # Repetition analysis
        repetition_analysis = repetition_analyzer.analyze(segments)

        # Summarization
        summarizer = Summarizer()
        summaries = summarizer.generate(
            clean_transcript,
            st.session_state.language
        )

        # Store everything in session state
        st.session_state.transcript_data = {
            'segments': segments,
            'diarization': diarization_result,
            'noise_events': noise_events,
            'overlap_events': overlap_events,
            'transcript_result': transcript_result
        }
        st.session_state.raw_transcript = raw_transcript
        st.session_state.clean_transcript = clean_transcript
        st.session_state.edited_raw = raw_transcript
        st.session_state.edited_clean = clean_transcript
        st.session_state.statistics = statistics
        st.session_state.filler_analysis = filler_analysis
        st.session_state.repetition_analysis = repetition_analysis
        st.session_state.summaries = summaries
        st.session_state.speakers = {seg['speaker']: seg['speaker'] for seg in segments if 'speaker' in seg}
        st.session_state.processing_complete = True

        # Clean up temporary file
        os.unlink(audio_path)

        st.success("Processing complete!")
        st.rerun()

    except Exception as e:
        st.error(f"An error occurred during processing: {str(e)}")
        st.exception(e)

def show_upload_tab():
    """Show the upload tab with file information."""
    if st.session_state.audio_file is not None:
        st.subheader("Uploaded File")
        col1, col2 = st.columns([1, 3])
        with col1:
            st.audio(st.session_state.audio_file, format=f'audio/{Path(st.session_state.audio_file.name).suffix[1:]}')
        with col2:
            st.write(f"**Filename:** {st.session_state.audio_file.name}")
            st.write(f"**File Size:** {len(st.session_state.audio_file.getvalue()) / (1024*1024):.2f} MB")
            st.write(f"**Detected Language:** {st.session_state.language.upper() if st.session_state.language else 'Not detected'}")
            if st.session_state.processing_complete:
                st.write(f"**Processing Status:** ✅ Complete")
            else:
                st.write(f"**Processing Status:** ⏳ Pending")

    st.divider()
    if st.session_state.processing_complete:
        st.subheader("Processing Statistics")
        stats = st.session_state.statistics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Duration", f"{stats.get('duration', 0):.1f} sec")
        with col2:
            st.metric("Word Count", f"{stats.get('word_count', 0):,}")
        with col3:
            st.metric("Speakers", stats.get('num_speakers', 0))
        with col4:
            st.metric("WPM", f"{stats.get('wpm', 0):.1f}")

def show_raw_transcript_tab():
    """Display the raw transcript with speaker labels and timestamps."""
    st.subheader("Raw Transcript")
    st.caption("Original wording with fillers, repetitions, and speech disfluencies preserved")

    if st.session_state.edited_raw:
        # Display with speaker colors and timestamps
        transcript_html = format_transcript_with_speakers(st.session_state.edited_raw, is_raw=True)
        st.markdown(transcript_html, unsafe_allow_html=True)

        # Option to download raw transcript
        st.download_button(
            label="Download Raw Transcript (.txt)",
            data=st.session_state.edited_raw,
            file_name=f"voxscribe_raw_transcript_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.txt",
            mime="text/plain"
        )
    else:
        st.info("No transcript available. Please process an audio file first.")

def show_clean_transcript_tab():
    """Display the cleaned transcript."""
    st.subheader("Clean Transcript")
    st.caption("Edited for readability: fillers and excessive repetitions removed, grammar improved")

    if st.session_state.edited_clean:
        transcript_html = format_transcript_with_speakers(st.session_state.edited_clean, is_raw=False)
        st.markdown(transcript_html, unsafe_allow_html=True)

        st.download_button(
            label="Download Clean Transcript (.txt)",
            data=st.session_state.edited_clean,
            file_name=f"voxscribe_clean_transcript_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.txt",
            mime="text/plain"
        )
    else:
        st.info("No clean transcript available. Please process an audio file first.")

def show_analytics_tab():
    """Display analytics dashboard."""
    st.subheader("Speech Analytics")

    if not st.session_state.processing_complete:
        st.info("No analytics available. Please process an audio file first.")
        return

    stats = st.session_state.statistics
    filler = st.session_state.filler_analysis
    repetition = st.session_state.repetition_analysis

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Audio Duration", f"{stats.get('duration', 0)/60:.1f} min")
    with col2:
        st.metric("Total Words", f"{stats.get('word_count', 0):,}")
    with col3:
        st.metric("Unique Words", f"{stats.get('unique_words', 0):,}")
    with col4:
        st.metric("Speaking Speed", f"{stats.get('wpm', 0):.1f} WPM")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Number of Speakers", stats.get('num_speakers', 0))
    with col2:
        st.metric("Filler Words", f"{filler.get('total_count', 0):,}")
    with col3:
        st.metric("Filler Percentage", f"{filler.get('percentage', 0):.1f}%")
    with col4:
        st.metric("Overlap Events", len(st.session_state.transcript_data.get('overlap_events', [])) if st.session_state.transcript_data else 0)

    # Speaker statistics
    st.divider()
    st.subheader("Speaker Statistics")
    if 'speakers_time' in stats and stats['speakers_time']:
        speaker_df = pd.DataFrame([
            {
                'Speaker': speaker,
                'Time (sec)': time,
                'Time (%)': f"{(time/stats['duration'])*100:.1f}%",
                'Word Count': stats['speakers_words'].get(speaker, 0),
                'Words (%)': f"{(stats['speakers_words'].get(speaker, 0)/stats['word_count'])*100:.1f}%" if stats['word_count'] > 0 else "0%"
            }
            for speaker, time in stats['speakers_time'].items()
        ])
        st.dataframe(speaker_df, use_container_width=True)
    else:
        st.info("No speaker data available")

    # Filler analysis
    st.divider()
    st.subheader("Filler Word Analysis")
    if filler.get('filler_counts'):
        filler_df = pd.DataFrame([
            {'Filler': word, 'Count': count, 'Percentage': f"{(count/filler['total_count'])*100:.1f}%"}
            for word, count in sorted(filler['filler_counts'].items(), key=lambda x: x[1], reverse=True)[:10]
        ])
        st.dataframe(filler_df, use_container_width=True)
    else:
        st.info("No filler words detected")

    # Repetition analysis
    st.divider()
    st.subheader("Repetition Analysis")
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Top 20 Repeated Words**")
        if repetition.get('word_counts'):
            words_df = pd.DataFrame([
                {'Word': word, 'Count': count}
                for word, count in sorted(repetition['word_counts'].items(), key=lambda x: x[1], reverse=True)[:20]
            ])
            st.dataframe(words_df, use_container_width=True)
        else:
            st.info("No repeated words")

    with col2:
        st.write("**Top 20 Repeated Phrases**")
        if repetition.get('phrase_counts'):
            phrases_df = pd.DataFrame([
                {'Phrase': phrase, 'Count': count}
                for phrase, count in sorted(repetition['phrase_counts'].items(), key=lambda x: x[1], reverse=True)[:20]
            ])
            st.dataframe(phrases_df, use_container_width=True)
        else:
            st.info("No repeated phrases")

    # Noise events
    st.divider()
    st.subheader("Noise Events Detected")
    noise_events = st.session_state.transcript_data.get('noise_events', []) if st.session_state.transcript_data else []
    if noise_events:
        noise_df = pd.DataFrame(noise_events)
        if not noise_df.empty and 'timestamp' in noise_df.columns and 'type' in noise_df.columns:
            noise_df['Timestamp'] = noise_df['timestamp'].apply(lambda x: str(timedelta(seconds=int(x))) if isinstance(x, (int, float)) else x)
            noise_df = noise_df[['Timestamp', 'type']].rename(columns={'type': 'Event Type'})
            st.dataframe(noise_df, use_container_width=True)
        else:
            st.dataframe(noise_events, use_container_width=True)
    else:
        st.info("No noise events detected")

def show_summary_tab():
    """Display AI-generated summaries."""
    st.subheader("AI-Generated Summaries")

    if not st.session_state.processing_complete or 'summaries' not in st.session_state:
        st.info("No summaries available. Please process an audio file first.")
        return

    summaries = st.session_state.summaries

    tab_short, tab_detailed, tab_points = st.tabs(["Short Summary", "Detailed Summary", "Key Points"])

    with tab_short:
        st.markdown(summaries.get('short', 'No short summary available'))

    with tab_detailed:
        st.markdown(summaries.get('detailed', 'No detailed summary available'))

    with tab_points:
        st.markdown(summaries.get('key_points', 'No key points available'))

def show_editor_tab():
    """Transcript editor for raw and clean versions."""
    st.subheader("Transcript Editor")

    if not st.session_state.processing_complete:
        st.info("No transcript to edit. Please process an audio file first.")
        return

    # Speaker renaming section
    st.write("### Speaker Renaming")
    if st.session_state.speakers:
        cols = st.columns(min(3, len(st.session_state.speakers)))
        for i, (original_name, _) in enumerate(st.session_state.speakers.items()):
            with cols[i % len(cols)]:
                new_name = st.text_input(
                    f"Rename {original_name}",
                    value=st.session_state.speakers.get(original_name, original_name),
                    key=f"speaker_rename_{original_name}"
                )
                if new_name != original_name:
                    st.session_state.speakers[original_name] = new_name
                    # Update transcripts with new speaker names
                    update_speaker_names_in_transcripts(original_name, new_name)

    st.divider()

    # Transcript editing
    col1, col2 = st.columns(2)

    with col1:
        st.write("### Edit Raw Transcript")
        edited_raw = st.text_area(
            "Raw Transcript",
            value=st.session_state.edited_raw,
            height=400,
            key="raw_editor"
        )
        if edited_raw != st.session_state.edited_raw:
            st.session_state.edited_raw = edited_raw

    with col2:
        st.write("### Edit Clean Transcript")
        edited_clean = st.text_area(
            "Clean Transcript",
            value=st.session_state.edited_clean,
            height=400,
            key="clean_editor"
        )
        if edited_clean != st.session_state.edited_clean:
            st.session_state.edited_clean = edited_clean

    if st.button("Apply Changes to Analytics", type="secondary"):
        # Recalculate analytics based on edited transcripts
        st.info("Analytics will be updated based on edited transcripts in a future version.")
        st.success("Transcript changes saved for export.")

def show_export_tab():
    """Export options for various formats."""
    st.subheader("Export Transcript")

    if not st.session_state.processing_complete:
        st.info("No transcript to export. Please process an audio file first.")
        return

    st.write("### Export Options")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Generate PDF Report", type="primary"):
            with st.spinner("Generating PDF..."):
                pdf_generator = PDFGenerator()
                pdf_bytes = pdf_generator.generate(
                    st.session_state.edited_raw,
                    st.session_state.edited_clean,
                    st.session_state.statistics,
                    st.session_state.filler_analysis,
                    st.session_state.repetition_analysis,
                    st.session_state.summaries,
                    st.session_state.language,
                    st.session_state.speakers,
                    st.session_state.transcript_data.get('noise_events', []),
                    st.session_state.transcript_data.get('overlap_events', []),
                    st.session_state.audio_file.name if st.session_state.audio_file else "audio_file"
                )

                st.download_button(
                    label="Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"voxscribe_report_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.pdf",
                    mime="application/pdf"
                )

    with col2:
        if st.button("Generate DOCX Report", type="primary"):
            with st.spinner("Generating DOCX..."):
                docx_generator = DOCXGenerator()
                docx_bytes = docx_generator.generate(
                    st.session_state.edited_raw,
                    st.session_state.edited_clean,
                    st.session_state.statistics,
                    st.session_state.filler_analysis,
                    st.session_state.repetition_analysis,
                    st.session_state.summaries,
                    st.session_state.language,
                    st.session_state.speakers,
                    st.session_state.transcript_data.get('noise_events', []),
                    st.session_state.transcript_data.get('overlap_events', []),
                    st.session_state.audio_file.name if st.session_state.audio_file else "audio_file"
                )

                st.download_button(
                    label="Download DOCX Report",
                    data=docx_bytes,
                    file_name=f"voxscribe_report_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )

    st.divider()

    # Simple text exports
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            label="Download Raw TXT",
            data=st.session_state.edited_raw,
            file_name=f"voxscribe_raw_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.txt",
            mime="text/plain"
        )
    with col2:
        st.download_button(
            label="Download Clean TXT",
            data=st.session_state.edited_clean,
            file_name=f"voxscribe_clean_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.txt",
            mime="text/plain"
        )
    with col3:
        # Generate markdown
        markdown_content = generate_markdown_report()
        st.download_button(
            label="Download Markdown",
            data=markdown_content,
            file_name=f"voxscribe_report_{st.session_state.audio_file.name if st.session_state.audio_file else 'audio'}.md",
            mime="text/markdown"
        )

def format_transcript_with_speakers(transcript_text, is_raw=True):
    """Format transcript with speaker labels and timestamps for display."""
    # This is a simplified version - in reality we'd parse the structured transcript
    # For now, we'll just return the text with basic formatting
    lines = transcript_text.split('\n')
    formatted_lines = []

    for line in lines:
        if line.strip():
            # Simple speaker detection (assuming format like "Speaker 1: ...")
            if line.startswith('Speaker ') and ':' in line:
                parts = line.split(':', 1)
                speaker = parts[0]
                content = parts[1] if len(parts) > 1 else ''
                # Apply speaker color (using Streamlit's markdown capabilities)
                formatted_lines.append(f"**{speaker}:** {content}")
            else:
                formatted_lines.append(line)
        else:
            formatted_lines.append(line)

    return '<br>'.join(formatted_lines)

def update_speaker_names_in_transcripts(old_name, new_name):
    """Update speaker names in both raw and clean transcripts."""
    if st.session_state.edited_raw:
        st.session_state.edited_raw = st.session_state.edited_raw.replace(old_name, new_name)
    if st.session_state.edited_clean:
        st.session_state.edited_clean = st.session_state.edited_clean.replace(old_name, new_name)

def generate_markdown_report():
    """Generate a markdown report of the transcription."""
    if not st.session_state.processing_complete:
        return "# No data available\n"

    md = f"""# Voxscribe AI Transcription Report

**File:** {st.session_state.audio_file.name if st.session_state.audio_file else 'Unknown'}
**Date:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
**Detected Language:** {st.session_state.language.upper() if st.session_state.language else 'Unknown'}

## Speech Statistics
- **Duration:** {st.session_state.statistics.get('duration', 0)/60:.1f} minutes
- **Word Count:** {st.session_state.statistics.get('word_count', 0):,}
- **Unique Words:** {st.session_state.statistics.get('unique_words', 0):,}
- **Speaking Speed:** {st.session_state.statistics.get('wpm', 0):.1f} WPM
- **Number of Speakers:** {st.session_state.statistics.get('num_speakers', 0)}
- **Filler Words:** {st.session_state.filler_analysis.get('total_count', 0):,}
- **Filler Percentage:** {st.session_state.filler_analysis.get('percentage', 0):.1f}%

## Speaker Information
"""

    if 'speakers_time' in st.session_state.statistics:
        for speaker, time in st.session_state.statistics['speakers_time'].items():
            display_name = st.session_state.speakers.get(speaker, speaker)
            md += f"- **{display_name}** ({speaker}): {time:.1f} seconds ({(time/st.session_state.statistics['duration'])*100:.1f}%)\n"

    md += f"""
## Raw Transcript
{st.session_state.edited_raw}

## Clean Transcript
{st.session_state.edited_clean}

## Summary
### Short Summary
{st.session_state.summaries.get('short', 'Not available')}

### Detailed Summary
{st.session_state.summaries.get('detailed', 'Not available')}

### Key Points
{st.session_state.summaries.get('key_points', 'Not available')}
"""

    return md

def show_upload_instructions():
    """Show instructions when no file has been processed."""
    st.markdown("""
    ## How to Use Voxscribe AI

    1. **Upload** an audio file (MP3, WAV, or M4A) using the sidebar
    2. **Optionally** specify the language (or leave on auto-detect)
    3. **Click Process Audio** and wait for analysis to complete
    4. **Explore** the tabs for transcript, analytics, summary, editing, and export

    ## Features
    - 🎯 Accurate multilingual transcription (English, Hindi, Kannada, Spanish, Italian, Portuguese)
    - 👥 Automatic speaker diarization and labeling
    - 🔊 Overlap and noise event detection
    - 📊 Comprehensive speech analytics and statistics
    - 🧹 Filler word and repetition analysis
    - 📝 AI-powered summarization
    - ✏️ Interactive transcript editor
    - 💾 Export to PDF, DOCX, TXT, and Markdown

    ## Supported Audio Formats
    - MP3, WAV, M4A (maximum 100 MB file size)

    ## Processing Notes
    - Transcription and diarization may take several minutes for longer audio files
    - All processing is done locally using open-source models
    - No data leaves your browser except for the final export
    """)

    st.info("👈 Please upload an audio file using the sidebar to get started")

if __name__ == "__main__":
    main()