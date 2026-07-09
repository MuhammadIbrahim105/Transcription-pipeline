"""
STEP 3: Transcribe each chunk, then stitch results together.
Maps to your pseudocode:
  1. take one chunk (with its start_offset)
  2. send chunk to whisper
  3. whisper returns segments (start, end, text) relative to the chunk
  4. add start_offset to each segment's start/end
  5. save corrected segments
  7. stitch all chunks' segments together, in order
"""

from faster_whisper import WhisperModel

# Loaded once, reused for every chunk (loading the model is slow,
# so we don't want to reload it per chunk).
_model = None


def _get_model():
    global _model
    if _model is None:
        # "base" is a small, fast Whisper model -- good enough for an assessment,
        # and a reasonable engineering tradeoff to mention in interview:
        # bigger models = more accurate but slower / more resource-hungry.
        _model = WhisperModel("base", device="cpu", compute_type="int8")
    return _model


def transcribe_chunk(chunk_path: str, start_offset: float):
    """
    Sends ONE chunk to Whisper, gets back segments, and corrects
    their timestamps using start_offset so they line up with the
    ORIGINAL full-length audio, not just this chunk.
    """
    model = _get_model()
    segments, _info = model.transcribe(chunk_path)

    corrected_segments = []
    for seg in segments:
        corrected_segments.append({
            "start": seg.start + start_offset,   # your step 4
            "end": seg.end + start_offset,
            "text": seg.text.strip()
        })

    return corrected_segments


def transcribe_pipeline(chunks: list):
    """
    Takes the list of chunks from chunk_audio(), transcribes each one,
    and stitches all segments together in order.

    Returns: full transcript text + a list of all timestamped segments.
    """
    all_segments = []

    # --- your step 7: process each chunk, in order ---
    for chunk in chunks:
        segments = transcribe_chunk(chunk["path"], chunk["start_offset"])
        all_segments.extend(segments)  # add these segments to the master list

    # Build the full plain-text transcript by joining all segment texts
    full_text = " ".join(seg["text"] for seg in all_segments)

    return {
        "text": full_text,
        "segments": all_segments
    }
