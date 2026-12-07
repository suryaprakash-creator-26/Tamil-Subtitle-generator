import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from sarvam_service import SarvamServiceError, transcribe_audio
from subtitle_generator import TimestampError, generate_srt, get_transcript


load_dotenv()

st.set_page_config(page_title="Tanglish Subtitle Generator", layout="centered")
st.markdown(
    """
    <style>
    .block-container { max-width: 760px; padding-top: 3rem; padding-bottom: 3rem; }
    [data-testid="stFileUploader"] { border: 1px solid #d9e2df; border-radius: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Tanglish Subtitle Generator")
st.write("Convert your Tamil audio into Tanglish subtitles instantly.")
st.divider()

uploaded_file = st.file_uploader(
    "Choose an audio file",
    type=["mp3", "wav", "m4a"],
    help="MP3, WAV, and M4A files up to 2 hours are supported.",
)

if uploaded_file is not None:
    st.caption(f"Selected file: {uploaded_file.name}")

if st.button("Generate Subtitles", type="primary", disabled=uploaded_file is None):
    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        st.error("Sarvam API key is missing. Add it to the SARVAM_API_KEY field in your .env file, then restart the app.")
    elif uploaded_file is not None:
        try:
            audio_bytes = uploaded_file.getvalue()
            with st.spinner("Transcribing your audio with Sarvam Saaras v4..."):
                response = transcribe_audio(audio_bytes, uploaded_file.name, api_key)
            transcript = get_transcript(response)
            if not transcript:
                raise SarvamServiceError("Sarvam returned an empty transcript. Check the audio and try again.")

            srt_text = None
            srt_error = None
            try:
                srt_text = generate_srt(response)
            except TimestampError as error:
                srt_error = str(error)

            st.session_state["subtitle_result"] = {
                "filename": uploaded_file.name,
                "transcript": transcript,
                "srt": srt_text,
                "srt_error": srt_error,
            }
        except SarvamServiceError as error:
            st.session_state.pop("subtitle_result", None)
            st.error(str(error))
        except Exception:
            st.session_state.pop("subtitle_result", None)
            st.error("Something went wrong while processing this audio. Check the file and your connection, then try again.")

result = st.session_state.get("subtitle_result")
if result and uploaded_file is not None and result["filename"] == uploaded_file.name:
    st.divider()
    st.subheader("Transcription")
    st.text_area("Tanglish transcript", value=result["transcript"], height=180, label_visibility="collapsed")

    if result["srt"]:
        st.download_button(
            "Download SRT",
            data=result["srt"].encode("utf-8"),
            file_name=f"{Path(result['filename']).stem}.srt",
            mime="application/x-subrip",
            type="primary",
        )
    else:
        st.warning(result["srt_error"] or "Sarvam did not return usable timestamps, so an SRT file cannot be created without inventing timing.")

    st.download_button(
        "Download TXT",
        data=result["transcript"].encode("utf-8"),
        file_name=f"{Path(result['filename']).stem}.txt",
        mime="text/plain; charset=utf-8",
    )