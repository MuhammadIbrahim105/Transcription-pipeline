import json
import os
 
from pipeline_step1_format import ensure_wav
from pipeline_step2_chunking import chunk_audio
 
# Allows testing the full pipeline without downloading Whisper's weights
MOCK_MODE = os.environ.get("MOCK_MODE", "true").lower() == "true"
 
 
def mock_transcribe_pipeline(chunks: list):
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
    wav_path = ensure_wav(input_audio_path)
    chunks = chunk_audio(wav_path)
 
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