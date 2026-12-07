# Tanglish Subtitle Generator

A small Streamlit app that turns Tamil or Tamil-English audio into Tanglish text and subtitles using Sarvam AI Saaras v4. Transcription uses Saaras `translit` mode directly; this project does not call a separate translation or transliteration API.

## What It Does

- Accepts MP3, WAV, and M4A files.
- Uses `saaras:v4`, `translit`, and Tamil (`ta-IN`) for transcription.
- Sends audio of 30 seconds or less through the speech-to-text REST workflow.
- Sends audio over 30 seconds through Sarvam's batch workflow. Batch files can be up to 2 hours.
- Shows the Tanglish transcript and provides UTF-8 `.txt` and `.srt` downloads.
- Requests `timestamp_granularity="word"` and uses returned word timestamps when available; returned segment or legacy timestamps are fallbacks.
- Does not invent timestamps. If Sarvam provides no usable timing, the app shows a warning and does not offer an SRT download.

## Requirements

- Python 3.10 or later
- A Sarvam AI API key with speech-to-text access
- Internet access while transcribing

## Setup on Windows

Open PowerShell in this project folder:

```powershell
cd "D:\Caption generator"
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, open Command Prompt and activate with:

```bat
.venv\Scripts\activate.bat
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Configure the API Key

Open `.env` and set your key:

```dotenv
SARVAM_API_KEY=your_sarvam_api_key_here
```

Replace the example value with your key. Do not put a real key in `README.md`, `.env.example`, or Python source files. `.env` is excluded by `.gitignore` and should not be committed or shared. If a key has been exposed, revoke it in Sarvam and use a newly generated key.

## Run the App

From the project folder, with the virtual environment active:

```powershell
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually <http://localhost:8501>. To stop the app, press `Ctrl+C` in the terminal running it. Restart after changing `.env` so the app loads the updated key.

## Use the App

1. Choose an MP3, WAV, or M4A file.
2. Select **Generate Subtitles** and wait for transcription. Long files may take longer because they use Sarvam's batch workflow.
3. Review the Tanglish transcript.
4. Select **Download SRT** for CapCut-compatible subtitles, or **Download TXT** for plain text.

If the API does not return usable timestamps, the transcript can still be downloaded as TXT, but no SRT is generated. This prevents subtitles from being assigned made-up timings.

## Project Files

- `app.py`: Streamlit interface, transcript preview, and downloads.
- `sarvam_service.py`: Audio validation and Sarvam REST/batch requests.
- `subtitle_generator.py`: SRT formatting from API-returned timestamps.
- `requirements.txt`: Python dependencies.
- `.env`: Local API key; do not commit this file.
- `.env.example`: Safe placeholder for the key configuration.
- `.gitignore`: Excludes `.env`, virtual environments, and Python cache files.
- `subtitle.md`: Full project requirements.

## Troubleshooting

- **Missing API key:** Add `SARVAM_API_KEY` to `.env`, then restart Streamlit.
- **Invalid key:** Check the key in Sarvam and replace it in `.env`; do not paste it into chat or source code.
- **Insufficient credits or rate limit:** Check your Sarvam account and try again later if rate limited.
- **Unsupported, empty, or unreadable audio:** Use a valid MP3, WAV, or M4A file.
- **File exceeds 2 hours:** Shorten the audio; Sarvam's documented batch limit is 2 hours per file.
- **No SRT download:** Sarvam did not return valid timestamps. The app will not fabricate them.
- **Port already in use:** Stop the other Streamlit process with `Ctrl+C`, or run `python -m streamlit run app.py --server.port 8502`.

## Sarvam Documentation

- [Speech-to-Text overview, supported formats, and limits](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/overview.md)
- [Word-level timestamp responses for REST and Batch](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/word-level-timestamps.md)
- [Batch speech-to-text workflow](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/batch-api.md)
- [Official Python SDK](https://docs.sarvam.ai/api/getting-started/sdks.md)
