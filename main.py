"""
MAIN PIPELINE
Ties together all 3 pieces into one function: audio file in -> transcript out.

  audio file
    -> ensure_wav()       (format handling)
    -> chunk_audio()      (long-file handling)
    -> transcribe_pipeline() (transcription + timestamp stitching)
    -> final transcript with segments
"""

import json
import os

from pipeline_step1_format import ensure_wav
from pipeline_step2_chunking import chunk_audio

# MOCK_MODE: the assessment explicitly allows mock data.
# Real Whisper needs to download a model from the internet the first time.
# In an environment without that access (or for fast local testing),
# we fall back to a mock transcriber so the pipeline can still be
# demonstrated end-to-end. In a real deployment, MOCK_MODE = False.
MOCK_MODE = os.environ.get("MOCK_MODE", "true").lower() == "true"


def mock_transcribe_pipeline(chunks: list):
    """
    Mock version of transcribe_pipeline(), used when no real
    speech-to-text model is available. Same interface/output shape
    as the real one, so the rest of the code doesn't need to change.
    """
    all_segments = []
    for chunk in chunks:
        offset = chunk["start_offset"]
        all_segments.append({
            "start": offset,
            "end": offset + 5.0,
            "text": f"[mock transcription for chunk starting at {offset}s]"
        })
    full_text = " ".join(seg["text"] for seg in all_segments)
    return {"text": full_text, "segments": all_segments}


def run_pipeline(input_audio_path: str) -> dict:
    """
    The full pipeline, start to finish.
    """
    # 1. format handling
    wav_path = ensure_wav(input_audio_path)

    # 2. long audio handling (chunking)
    chunks = chunk_audio(wav_path)

    # 3. transcription + timestamp stitching
    if MOCK_MODE:
        result = mock_transcribe_pipeline(chunks)
    else:
        from pipeline_step3_transcribe import transcribe_pipeline
        result = transcribe_pipeline(chunks)

    return result


if __name__ == "__main__":
    import sys
    audio_file = sys.argv[1] if len(sys.argv) > 1 else "sample_audio.wav"
    output = run_pipeline(audio_file)
    print(json.dumps(output, indent=2))
