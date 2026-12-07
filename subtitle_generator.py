import math


MAX_CAPTION_CHARACTERS = 42
MAX_CAPTION_WORDS = 8
MAX_WORD_GAP_SECONDS = 1.0


class TimestampError(ValueError):
    """Raised when Sarvam did not return usable subtitle timestamps."""


def _as_dict(value):
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    return {}


def get_transcript(response):
    return str(_as_dict(response).get("transcript", "")).strip()


def _valid_interval(start, end):
    try:
        start = float(start)
        end = float(end)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
        return None
    return start, end


def _format_timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def _wrap_text(text):
    lines = []
    current_line = ""
    for word in text.split():
        candidate = f"{current_line} {word}".strip()
        if current_line and len(candidate) > MAX_CAPTION_CHARACTERS:
            lines.append(current_line)
            current_line = word
        else:
            current_line = candidate
    if current_line:
        lines.append(current_line)
    return "\n".join(lines)


def _render_cues(cues):
    if not cues:
        raise TimestampError("Sarvam did not return usable timestamps, so an SRT file cannot be created without inventing timing.")

    blocks = []
    for number, (start, end, text) in enumerate(cues, start=1):
        blocks.append(
            f"{number}\n{_format_timestamp(start)} --> {_format_timestamp(end)}\n{_wrap_text(text)}"
        )
    return "\n\n".join(blocks) + "\n"


def _word_cues(words):
    cues = []
    current_words = []

    def flush_words():
        if current_words:
            cues.append((current_words[0][1], current_words[-1][2], " ".join(item[0] for item in current_words)))
            current_words.clear()

    for item in words:
        word = _as_dict(item)
        text = str(word.get("text", "")).strip()
        interval = _valid_interval(word.get("start"), word.get("end"))
        if not text or interval is None:
            flush_words()
            continue

        start, end = interval
        candidate_text = " ".join([entry[0] for entry in current_words] + [text])
        gap = start - current_words[-1][2] if current_words else 0
        sentence_ended = bool(current_words and current_words[-1][0].endswith((".", "?", "!")))
        if current_words and (
            len(current_words) >= MAX_CAPTION_WORDS
            or len(candidate_text) > MAX_CAPTION_CHARACTERS
            or gap > MAX_WORD_GAP_SECONDS
            or sentence_ended
        ):
            flush_words()
        current_words.append((text, start, end))

    flush_words()
    return cues


def _segment_cues(segments):
    cues = []
    for item in segments:
        segment = _as_dict(item)
        text = str(segment.get("text", "")).strip()
        interval = _valid_interval(segment.get("start"), segment.get("end"))
        if text and interval is not None:
            cues.append((interval[0], interval[1], text))
    return cues


def _legacy_segment_cues(timestamps):
    legacy = _as_dict(timestamps)
    texts = legacy.get("words", [])
    starts = legacy.get("start_time_seconds", [])
    ends = legacy.get("end_time_seconds", [])
    cues = []
    for text, start, end in zip(texts, starts, ends):
        interval = _valid_interval(start, end)
        if str(text).strip() and interval is not None:
            cues.append((interval[0], interval[1], str(text).strip()))
    return cues


def generate_srt(response):
    data = _as_dict(response)

    words = data.get("words") or []
    if words:
        return _render_cues(_word_cues(words))

    segments = data.get("segments") or []
    if segments:
        return _render_cues(_segment_cues(segments))

    legacy_cues = _legacy_segment_cues(data.get("timestamps"))
    return _render_cues(legacy_cues)