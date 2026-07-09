"""
STEP 2: Long audio handling (chunking)
Maps to your pseudocode:
  2. check audio length
  3. if <= 30 seconds, no need to chunk
  4. if > 30 seconds, split into 30-second chunks
  6. remember each chunk's start_offset (position in the ORIGINAL file)
"""

import os
from pydub import AudioSegment

CHUNK_LENGTH_MS = 30 * 1000  # 30 seconds, in milliseconds (pydub works in ms)


def chunk_audio(wav_path: str, output_dir: str = "chunks"):
    """
    Takes a WAV file. If it's short, returns it as a single chunk.
    If it's long, splits it into 30-second pieces.

    Returns: a list of dicts, each like:
      {"path": "chunks/chunk_0.wav", "start_offset": 0}
      {"path": "chunks/chunk_1.wav", "start_offset": 30}
      ...
    start_offset is in SECONDS, and tells us where this chunk
    sits in the original, full-length audio.
    """
    audio = AudioSegment.from_file(wav_path)
    total_length_ms = len(audio)  # pydub gives length in milliseconds

    # --- your step 3: if short enough, no chunking needed ---
    if total_length_ms <= CHUNK_LENGTH_MS:
        return [{"path": wav_path, "start_offset": 0}]

    # --- your step 4: split into 30-second chunks ---
    os.makedirs(output_dir, exist_ok=True)
    chunks = []

    num_chunks = (total_length_ms // CHUNK_LENGTH_MS) + 1

    for i in range(num_chunks):
        start_ms = i * CHUNK_LENGTH_MS
        end_ms = min(start_ms + CHUNK_LENGTH_MS, total_length_ms)

        if start_ms >= total_length_ms:
            break  # nothing left to cut

        piece = audio[start_ms:end_ms]  # pydub lets you "slice" audio like a list

        chunk_path = os.path.join(output_dir, f"chunk_{i}.wav")
        piece.export(chunk_path, format="wav")

        # --- your step 6: remember start_offset, in SECONDS ---
        chunks.append({
            "path": chunk_path,
            "start_offset": start_ms / 1000
        })

    return chunks
