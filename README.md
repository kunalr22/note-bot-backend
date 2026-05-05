# note-bot-backend

Backend service that converts lecture recordings into structured study notes. Upload a video or audio file, and the pipeline transcribes it, analyzes slides per chapter, and generates notes and flashcards.

## How it works

```
Upload (video/audio)
    │
    ▼
Download from R2
    │
    ├─ Extract audio (ffmpeg) ──► Transcribe + detect chapters (AssemblyAI)
    │                                          │
    │                              For each chapter:
    │                                          │
    └─ Sample frames within chapter window ────┤
       (ffmpeg, scales with duration)          │
                                               ▼
                                     Analyze slides (Gemini Flash)
                                               │
                                               ▼
                                     Generate chapter notes (Gemini Flash)
                                               │
                                   Concatenate all chapter notes
                                               │
                                               ▼
                                     Save to Supabase + delete raw file
```

The worker polls Supabase every 5 seconds for pending jobs and processes them one at a time. If no chapters are detected, it falls back to generating notes from the full transcript in one pass.

## Output

Each processed upload gets:

- **Notes** — structured markdown notes, generated per chapter and concatenated
- **Flashcards** — 0–3 cards per chapter for the most testable concepts

## Stack

| Layer | Service |
|---|---|
| API | FastAPI |
| Job queue | Supabase (uploads table) |
| File storage | Cloudflare R2 |
| Transcription | AssemblyAI |
| Vision + notes | Google Gemini Flash |
| Audio/video processing | ffmpeg |

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your keys:
   ```bash
   cp .env.example .env
   ```

3. Run the server:
   ```bash
   fastapi dev
   ```

## Environment variables

```
SUPABASE_URL
SUPABASE_SERVICE_ROLE_KEY
R2_ACCESS_KEY_ID
R2_SECRET_ACCESS_KEY
R2_BUCKET_NAME
R2_PUBLIC_URL
CLOUDFLARE_ACCOUNT_ID
CLOUDFLARE_TOKEN
ASSEMBLYAI_API_KEY
GEMINI_API_KEY
```

## Project structure

```
main.py              # FastAPI app + worker startup
worker.py            # Job polling loop
lib/
  supabase.py        # Supabase client
  r2.py              # Cloudflare R2 client
processing/
  ffmpeg.py          # Audio extraction + uniform frame sampling
  transcription.py   # AssemblyAI transcription with chapter detection
  vision.py          # Gemini slide analysis (batched)
  notes.py           # Gemini note generation (per chapter + fallback)
```
