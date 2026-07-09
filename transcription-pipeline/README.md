# Audio Transcription Pipeline

A simple pipeline that takes an audio file (any common format), converts it
to a consistent format, splits long files into manageable chunks, transcribes
each chunk using an open-source speech-to-text model, and stitches everything
back into one transcript with accurate, corrected timestamps.

## How it works (high level)

```
audio file (mp3/wav/etc)
      |
      v
ensure_wav()           -> converts to 16kHz mono WAV if needed (pipeline_step1_format.py)
      |
      v
chunk_audio()          -> splits into 30-second chunks if audio is long (pipeline_step2_chunking.py)
      |
      v
transcribe_pipeline()  -> sends each chunk to Whisper, corrects timestamps, stitches results (pipeline_step3_transcribe.py)
      |
      v
final transcript: { "text": "...", "segments": [{start, end, text}, ...] }
```

Run it with:
```bash
pip install -r requirements.txt
python main.py path/to/audio.mp3
```

By default the pipeline runs in `MOCK_MODE` (set via the `MOCK_MODE` env var),
which returns placeholder transcriptions instead of running a real model.
This was a deliberate choice — see "Design Decisions" below.

## Design Decisions

**Why Whisper (via faster-whisper)?**
Whisper is a well-established open-source speech-to-text model that already
returns segment-level timestamps out of the box, which directly satisfies the
"timestamps per segment" requirement without extra work. `faster-whisper` is
a reimplementation optimized for speed/lower memory use, which matters if
this were ever deployed to handle multiple concurrent requests.

**Why convert everything to WAV first, instead of handling each format separately?**
Writing custom parsing logic per audio format doesn't scale and is
error-prone. `ffmpeg` (used here via the `pydub` library) already reliably
decodes nearly every common audio format. Normalizing early means every
later step in the pipeline only ever has to deal with one consistent format
(16kHz mono WAV) — which is also the format Whisper was trained on.

**Why chunk long audio into 30-second pieces?**
Whisper processes audio most reliably in shorter windows; feeding it a
multi-hour file directly is both slower and more memory-intensive than
necessary. Chunking also opens the door to parallelizing transcription across
multiple workers in a production setting (see System Design below).

**Why does each chunk track a `start_offset`?**
Whisper returns timestamps *relative to whatever audio it was given*. If
chunk 3 starts at the 90-second mark of the original file, Whisper's
timestamps for that chunk will start counting from 0, not 90. Without
correcting for this, the final stitched transcript would have wrong,
repeating timestamps. `start_offset` is added back into every segment's
start/end time before merging, so the final timestamps are accurate against
the original, full-length audio.

**Why is there a `MOCK_MODE`?**
The assessment explicitly allows mock data. Running a real Whisper model
requires downloading model weights, which may not be available in every
environment (e.g., restricted network access, quick local testing, CI). The
pipeline is structured so `mock_transcribe_pipeline()` and the real
`transcribe_pipeline()` share the exact same input/output shape — meaning
swapping mock for real is a one-line change (`MOCK_MODE=false`), and none of
the rest of the pipeline needs to know or care which one is running.

## Part 2: System Design

**Concurrent uploads:**
Each upload is treated as an independent, asynchronous job. The API accepts
the file, stores it, and immediately returns a `job_id` — the actual
transcription work is handed off to a background worker queue (e.g., Celery
with Redis/RabbitMQ, or a managed queue like AWS SQS). This lets multiple
uploads be processed in parallel by separate workers, without one long
request blocking or timing out others.

**Storage:**
Raw audio files are stored in object storage (e.g., AWS S3, or local disk at
small scale) rather than a database, since databases aren't designed for
large binary blobs. Transcripts (text + timestamped segments) are stored in a
relational database (e.g., PostgreSQL), in a table linking
`job_id -> audio_file_path -> segments (JSON) -> status`. This separates
"large binary storage" from "structured, queryable data" — a standard
pattern for this kind of workload.

**Retry / recovery of failed transcriptions:**
Each job has a `status` field (`pending`, `processing`, `done`, `failed`).
If a job fails (corrupted file, worker crash, out-of-memory on a huge file),
it's marked `failed` with an error message, and automatically re-queued with
exponential backoff, up to a small max retry count (e.g., 3). If it keeps
failing after that, it's flagged for manual review instead of retried
indefinitely, to avoid infinite failure loops silently consuming resources.

**Exposing this as an API:**
A simple REST API (e.g., FastAPI):
- `POST /transcribe` — accepts an audio file upload, stores it, enqueues the
  job, and returns a `job_id` immediately (does not block on transcription).
- `GET /transcribe/{job_id}` — returns the current status, and the transcript
  with timestamps once processing is complete.

This matches the async pattern above: uploads return instantly, and clients
poll (or could use a webhook) for the completed result — appropriate since
transcription of long files can take longer than a typical HTTP request
timeout would allow.

## Project structure

```
transcription-pipeline/
├── main.py                        # entry point, ties the pipeline together
├── pipeline_step1_format.py       # format detection + WAV conversion
├── pipeline_step2_chunking.py     # splitting long audio into chunks
├── pipeline_step3_transcribe.py   # Whisper transcription + timestamp correction
├── requirements.txt
├── sample_data/                   # example audio file for testing
└── README.md
```
