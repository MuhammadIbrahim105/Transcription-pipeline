from faster_whisper import WhisperModel

_model = None


def _get_model():
    global _model
    if _model is None:
        # "base" trades some accuracy for speed/memory - reasonable default,
        # would use a bigger model if accuracy mattered more than latency
        _model = WhisperModel("base", device="cpu", compute_type="int8")
    return _model


def transcribe_chunk(chunk_path: str, start_offset: float):
    """
    Transcribe one chunk and shift its segment timestamps by start_offset,
    since Whisper returns times relative to the chunk, not the full file.
    """
    model = _get_model()
    segments, _info = model.transcribe(chunk_path)

    corrected_segments = []
    for seg in segments:
        corrected_segments.append({
            "start": seg.start + start_offset,
            "end": seg.end + start_offset,
            "text": seg.text.strip()
        })

    return corrected_segments


def transcribe_pipeline(chunks: list):
    all_segments = []
    for chunk in chunks:
        segments = transcribe_chunk(chunk["path"], chunk["start_offset"])
        all_segments.extend(segments)

    full_text = " ".join(seg["text"] for seg in all_segments)

    return {"text": full_text, "segments": all_segments}