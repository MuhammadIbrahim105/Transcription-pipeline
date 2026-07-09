import os
from pydub import AudioSegment

CHUNK_LENGTH_MS = 30 * 1000  # Whisper handles ~30s windows most reliably


def chunk_audio(wav_path: str, output_dir: str = "chunks"):
    """
    Split audio into 30-second chunks if it's longer than that.
    Each chunk keeps track of its start_offset (its position, in seconds,
    within the original file) - needed later to correct timestamps.
    """
    audio = AudioSegment.from_file(wav_path)
    total_length_ms = len(audio)

    if total_length_ms <= CHUNK_LENGTH_MS:
        return [{"path": wav_path, "start_offset": 0}]

    os.makedirs(output_dir, exist_ok=True)
    chunks = []
    num_chunks = (total_length_ms // CHUNK_LENGTH_MS) + 1

    for i in range(num_chunks):
        start_ms = i * CHUNK_LENGTH_MS
        end_ms = min(start_ms + CHUNK_LENGTH_MS, total_length_ms)

        if start_ms >= total_length_ms:
            break

        piece = audio[start_ms:end_ms]
        chunk_path = os.path.join(output_dir, f"chunk_{i}.wav")
        piece.export(chunk_path, format="wav")

        chunks.append({
            "path": chunk_path,
            "start_offset": start_ms / 1000
        })

    return chunks