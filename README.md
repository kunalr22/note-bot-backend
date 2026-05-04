# note-bot-backend

Backend service that converts lecture recordings into structured study notes. Upload a video or audio file, and the pipeline transcribes it, analyzes slide content, and generates notes, flashcards, and key terms.

## How it works

```
Upload (video/audio)
    │
    ▼
Download from R2
    │
    ├─ Extract audio (ffmpeg) ──► Transcribe (AssemblyAI)
    │
    └─ Extract keyframes (ffmpeg) ──► Analyze slides (Gemini Flash)
                                              │
                                              ▼
                                    Generate notes (Gemini Pro)
                                              │
                                              ▼
                                    Save to Supabase + delete raw file
```

The worker polls Supabase every 5 seconds for pending jobs and processes them one at a time.

## Output

Each processed upload gets:

- **Summary** — 3–5 sentence overview of the lecture
- **Notes** — full structured markdown notes with headers and bullet points
- **Key terms** — 8–15 definitions of important concepts
- **Flashcards** — 10–20 Q&A cards covering testable material

## Stack

| Layer | Service |
|---|---|
| API | FastAPI |
| Job queue | Supabase (uploads table) |
| File storage | Cloudflare R2 |
| Transcription | AssemblyAI |
| Vision + notes | Google Gemini |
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
   uvicorn main:app --reload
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
  ffmpeg.py          # Audio extraction + keyframe detection
  transcription.py   # AssemblyAI transcription
  vision.py          # Gemini slide analysis
  notes.py           # Gemini note generation
```
