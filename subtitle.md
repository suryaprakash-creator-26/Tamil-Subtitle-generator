# Tanglish Subtitle Generator – Project Instructions

## 1. Project Objective

Build a simple web application that accepts an audio file and converts spoken Tamil/Tanglish into readable Tanglish subtitles using the Sarvam AI Saaras v4 speech-to-text API.

The main goal is to generate subtitles directly in English-script Tamil (Tanglish), without requiring a separate translation or transliteration API.

This application is primarily for personal video editing and Instagram fitness content.

## 2. Core Technology

- Language: Python
- Frontend: Streamlit
- Speech-to-text: Sarvam AI Saaras v4
- Output formats: SRT and TXT
- API authentication: Sarvam API key stored securely in `.env`

Use simple, beginner-friendly Python code.

## 3. Main Workflow

1. User uploads an audio file.
2. Application validates the audio file.
3. Application sends audio to Sarvam Saaras v4.
4. Use `translit` mode to generate Tanglish directly.
5. Receive transcription and available timestamps.
6. Convert the timestamped transcription into a valid SRT subtitle file.
7. Display the generated Tanglish transcript.
8. Provide download buttons for SRT and TXT.

## 4. Functional Requirements

### Audio Upload
- Support MP3, WAV and M4A formats.
- Show uploaded filename.
- Show a clear error for unsupported or invalid files.
- Handle long audio files appropriately.

### Sarvam API Integration
- Use the existing general Sarvam API key.
- Model: `saaras:v4`.
- Mode: `translit`.
- Language: Tamil (`ta-IN`) where supported.
- Preserve English words naturally when the speaker mixes Tamil and English.
- Do not translate the speech into formal English.
- Do not use a separate transliteration API.

Important:
- Check the latest official Sarvam API documentation before implementing.
- Use the correct API endpoint and request format.
- Use REST for supported short clips and batch transcription for longer audio files.
- Handle API errors, timeouts and insufficient credits gracefully.
- Never expose the API key in the UI or source code.

### Subtitle Generation
- Generate valid `.srt` format.
- Use actual timestamps returned by the API.
- Use word-level timestamps if available.
- If only segment-level timestamps are available, create subtitles using those segments.
- Never invent timestamps.
- Break long subtitle lines into readable chunks.
- Keep subtitle text synchronized with the audio as accurately as the returned timestamps allow.
- Use standard SRT numbering and timestamp format.

Example:

1
00:00:01,000 --> 00:00:03,500
Namma daily gym ku porom

2
00:00:03,500 --> 00:00:06,000
Aana proper ah workout panromaa?

### Download
- Download subtitles as `.srt`.
- Download plain transcription as `.txt`.
- Use UTF-8 encoding.
- Make downloaded SRT compatible with CapCut.

## 5. User Interface

Create a clean, minimal, modern interface.

Application title:
**Tanglish Subtitle Generator**

Subtitle:
Convert your Tamil audio into Tanglish subtitles instantly.

The screen should contain:

1. Audio upload section.
2. Generate Subtitles button.
3. Processing indicator.
4. Transcription preview.
5. SRT download button.
6. TXT download button.

Keep the UI simple and responsive.

Avoid unnecessary animations, complicated dashboards and extra pages.

## 6. Security Requirements

- Store the API key in `.env`.
- Read the key using environment variables.
- Include `.env` in `.gitignore`.
- Provide a `.env.example` containing a placeholder only.
- Never hardcode or print the actual API key.
- Do not upload or permanently store audio files on an external server other than the Sarvam API processing required.

## 7. Suggested Project Structure

Tanglish_Subtitle_Generator/
- app.py
- sarvam_service.py
- subtitle_generator.py
- requirements.txt
- .env
- .env.example
- .gitignore
- subtitle.md

Keep the application modular and easy to understand.

## 8. Error Handling

Handle these situations:

- Missing API key.
- Invalid API key.
- Insufficient API credits.
- Unsupported audio format.
- Empty audio file.
- API timeout.
- Network failure.
- Transcription failure.
- Missing timestamps.

Show useful messages to the user instead of raw Python errors.

## 9. Development Rules

- Build only the features listed in this document.
- Do not add login, registration, database, payment or subscription features.
- Do not add unnecessary AI models.
- Keep API usage economical.
- Avoid unnecessary API calls.
- Do not fake transcription results or timestamps.
- Follow official Sarvam documentation.
- Write clean, readable Python code.
- Test the application using a real audio file.
- Fix errors before declaring the project complete.

## 10. Final Acceptance Criteria

The project is complete only when:

1. The application launches successfully.
2. Audio upload works.
3. Sarvam API integration works.
4. Direct Tanglish transcription works.
5. Timestamped SRT generation works using actual API timestamps.
6. TXT download works.
7. SRT download works.
8. The downloaded SRT can be imported into CapCut.
9. API errors are handled properly.
10. The API key remains secure.

**Primary priority: Accurate Tanglish transcription and correctly synchronized subtitles.**