import os
from pydub import AudioSegment


def ensure_wav(input_path: str, output_dir: str = "converted") -> str:
    """Convert any audio file to 16kHz mono WAV, the format Whisper expects."""
    file_ext = os.path.splitext(input_path)[1].lower()

    if file_ext == ".wav":
        return input_path

    os.makedirs(output_dir, exist_ok=True)

    # pydub uses ffmpeg under the hood, so this handles mp3/m4a/ogg/etc
    # without needing format-specific parsing logic
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_frame_rate(16000).set_channels(1)

    filename = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join(output_dir, f"{filename}.wav")
    audio.export(output_path, format="wav")

    return output_path