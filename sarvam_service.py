import json
import math
import tempfile
import wave
from pathlib import Path

from mutagen import File as MutagenFile
from sarvamai import SarvamAI


REST_MAX_SECONDS = 30
BATCH_MAX_SECONDS = 2 * 60 * 60
SUPPORTED_SUFFIXES = {".mp3", ".wav", ".m4a"}


class SarvamServiceError(Exception):
    """An error that can be shown safely in the app interface."""


def _audio_duration(path):
    try:
        if path.suffix.lower() == ".wav":
            with wave.open(str(path), "rb") as audio:
                duration = audio.getnframes() / audio.getframerate()
        else:
            audio = MutagenFile(path)
            duration = float(audio.info.length) if audio and audio.info else 0
    except Exception as error:
        raise SarvamServiceError("This audio file is invalid or could not be read. Try a valid MP3, WAV, or M4A file.") from error

    if not math.isfinite(duration) or duration <= 0:
        raise SarvamServiceError("This audio file is empty or its duration could not be read. Try a valid MP3, WAV, or M4A file.")
    if duration > BATCH_MAX_SECONDS:
        raise SarvamServiceError("Audio files longer than 2 hours are not supported by Sarvam's batch transcription API.")
    return duration


def _api_error_message(error):
    status_code = getattr(error, "status_code", None)
    body = getattr(error, "body", None)
    if isinstance(body, dict):
        detail = body.get("error", body)
        message = detail.get("message", "") if isinstance(detail, dict) else ""
        code = detail.get("code", "") if isinstance(detail, dict) else ""
    else:
        message = ""
        code = ""

    if status_code == 403 or code in {"invalid_api_key_error", "authentication_error"}:
        return "Sarvam rejected the API key. Check SARVAM_API_KEY in your .env file."
    if status_code == 402 or code == "insufficient_quota_error":
        return "Your Sarvam account has insufficient credits. Check the account balance and try again."
    if status_code == 429:
        if code == "insufficient_quota_error":
            return "Your Sarvam account has insufficient credits. Check the account balance and try again."
        return "Sarvam is receiving too many requests right now. Wait a little and try again."
    if status_code in {400, 413, 422}:
        return "Sarvam could not process this audio request. Check that the file is valid and within the supported duration."
    if status_code in {500, 502, 503, 504}:
        return "Sarvam is temporarily unavailable. Please try again later."
    if message:
        return f"Sarvam could not complete the transcription: {message}"
    return "Sarvam could not complete the transcription. Please try again."


def _response_data(response):
    if isinstance(response, dict):
        return response
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if hasattr(response, "dict"):
        return response.dict()
    return {"transcript": getattr(response, "transcript", "")}


def _transcribe_short(client, path):
    with path.open("rb") as audio_file:
        response = client.speech_to_text.transcribe(
            file=audio_file,
            model="saaras:v4",
            mode="translit",
            language_code="ta-IN",
            timestamp_granularity="word",
        )
    return _response_data(response)


def _transcribe_batch(client, audio_path, output_dir):
    job = client.speech_to_text_job.create_job(
        model="saaras:v4",
        mode="translit",
        language_code="ta-IN",
        timestamp_granularity="word",
    )
    job.upload_files(file_paths=[str(audio_path)])
    job.start()
    job.wait_until_complete(poll_interval=5, timeout=7200)

    file_results = job.get_file_results()
    if not file_results.get("successful"):
        failed = file_results.get("failed", [])
        details = failed[0].get("error_message", "") if failed else ""
        if details:
            raise SarvamServiceError(f"Sarvam could not transcribe this audio: {details}")
        raise SarvamServiceError("Sarvam's batch transcription failed. Please try again later.")

    job.download_outputs(output_dir=str(output_dir))
    output_files = sorted(output_dir.glob("*.json"))
    if not output_files:
        raise SarvamServiceError("Sarvam completed transcription but did not provide a result file.")

    try:
        with output_files[0].open("r", encoding="utf-8") as output_file:
            return json.load(output_file)
    except (OSError, json.JSONDecodeError) as error:
        raise SarvamServiceError("Sarvam returned a result that could not be read. Please try again.") from error


def transcribe_audio(audio_bytes, filename, api_key):
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise SarvamServiceError("Unsupported file format. Upload an MP3, WAV, or M4A audio file.")
    if not audio_bytes:
        raise SarvamServiceError("The uploaded audio file is empty.")

    try:
        client = SarvamAI(api_subscription_key=api_key, timeout=120.0)
        with tempfile.TemporaryDirectory(prefix="tanglish_subtitles_") as temporary_directory:
            temporary_path = Path(temporary_directory)
            audio_path = temporary_path / f"audio{suffix}"
            audio_path.write_bytes(audio_bytes)
            duration = _audio_duration(audio_path)

            if duration <= REST_MAX_SECONDS:
                return _transcribe_short(client, audio_path)

            return _transcribe_batch(client, audio_path, temporary_path / "results")
    except SarvamServiceError:
        raise
    except TimeoutError as error:
        raise SarvamServiceError("Sarvam took too long to finish. Try again, or use a shorter audio file.") from error
    except Exception as error:
        error_name = type(error).__name__.lower()
        if "timeout" in error_name:
            raise SarvamServiceError("The request to Sarvam timed out. Check your connection and try again.") from error
        if "connect" in error_name or "network" in error_name:
            raise SarvamServiceError("Could not connect to Sarvam. Check your internet connection and try again.") from error
        if hasattr(error, "status_code"):
            raise SarvamServiceError(_api_error_message(error)) from error
        raise SarvamServiceError("Sarvam could not complete the transcription. Please try again.") from error