import asyncio
import traceback
import tempfile
import os
import shutil
from lib.supabase import supabase
from lib.r2 import download_file, delete_file
from processing.ffmpeg import extract_audio, extract_keyframes
from processing.transcription import transcribe
from processing.vision import extract_visual_content
from processing.notes import generate_notes

POLL_INTERVAL = 5  # seconds

async def claim_next_job() -> dict | None:
    result = (
        supabase.table("uploads")
        .select("*")
        .eq("status", "pending")
        .limit(1)
        .execute()
    )

    if not result.data:
        return None

    job = result.data[0]

    updated = (
        supabase.table("uploads")
        .update({"status": "processing"})
        .eq("id", job["id"])
        .eq("status", "pending")
        .execute()
    )

    if not updated.data:
        return None

    return job

async def run_job(job: dict):
    upload_id = job["id"]
    tmp_dir = tempfile.mkdtemp()

    try:
        print(f"[worker] starting {upload_id} — {job['filename']}")
        is_video = job["mime_type"].startswith("video/")

        ext = job["filename"].split(".")[-1]
        raw_file = os.path.join(tmp_dir, f"source.{ext}")
        print(f"[worker] downloading from R2...")
        download_file(job["file_path"], raw_file)

        if is_video:
            audio_file = os.path.join(tmp_dir, "audio.mp3")
            print(f"[worker] extracting audio...")
            extract_audio(raw_file, audio_file)
        else:
            audio_file = raw_file

        print(f"[worker] transcribing...")
        transcript_result = transcribe(audio_file)
        transcript_text = transcript_result["text"]

        visual_content = None
        if is_video:
            frames_dir = os.path.join(tmp_dir, "frames")
            print(f"[worker] extracting keyframes...")
            frame_paths = extract_keyframes(raw_file, frames_dir)
            print(f"[worker] found {len(frame_paths)} keyframes, analyzing...")
            visual_content = extract_visual_content(frame_paths) if frame_paths else None

        print(f"[worker] generating notes...")
        notes = generate_notes(transcript_text, visual_content)

        supabase.table("uploads").update({
            "status": "done",
            "transcript": transcript_text,
            "notes": notes["notes"],
            "summary": notes["summary"],
            "key_terms": notes["key_terms"],
            "flashcards": notes["flashcards"],
        }).eq("id", upload_id).execute()

        delete_file(job["file_path"])

        print(f"[worker] completed {upload_id}")

    except Exception as e:
        print(f"[worker] error on {upload_id}: {e}")
        traceback.print_exc()
        supabase.table("uploads").update({
            "status": "error",
            "error_message": str(e),
        }).eq("id", upload_id).execute()

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

async def worker_loop():
    print("[worker] started")
    while True:
        try:
            job = await claim_next_job()
            if job:
                await run_job(job)
            else:
                await asyncio.sleep(POLL_INTERVAL)
        except Exception as e:
            print(f"[worker] unexpected error in loop: {e}")
            await asyncio.sleep(POLL_INTERVAL)
