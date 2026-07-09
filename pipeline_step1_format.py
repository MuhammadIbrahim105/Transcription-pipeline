"""
STEP 1: Format handling
Maps directly to your pseudocode:
  1. audio file
  2. check format
  3. if WAV then ok
  4. if not then convert it into WAV
  5. END
"""

import os
from pydub import AudioSegment


def ensure_wav(input_path: str, output_dir: str = "converted") -> str:
    """
    Takes any audio file. If it's already WAV, returns it as-is.
    If not (mp3, m4a, etc), converts it to WAV first.

    Returns: path to a WAV file we can safely pass to Whisper.
    """
    # --- your step 2: check format ---
    file_ext = os.path.splitext(input_path)[1].lower()  # e.g. ".mp3"

    # --- your step 3: if WAV then ok ---
    if file_ext == ".wav":
        return input_path  # nothing to do, already correct format

    # --- your step 4: if not, convert to WAV ---
    os.makedirs(output_dir, exist_ok=True)
    audio = AudioSegment.from_file(input_path)  # pydub uses ffmpeg under the hood
                                                  # this line works for mp3, m4a, ogg, etc
                                                  # ffmpeg auto-detects the format for us

    # Whisper works best with 16kHz mono audio, so we normalize it here too.
    # This isn't strictly required by your pseudocode, but it's the kind of
    # detail an interviewer will ask about ("why 16kHz mono?")
    audio = audio.set_frame_rate(16000).set_channels(1)

    filename = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join(output_dir, f"{filename}.wav")
    audio.export(output_path, format="wav")

    return output_path
