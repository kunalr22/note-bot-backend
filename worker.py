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
from processing.notes import generate_chapter_notes, generate_notes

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

def get_chapter_text(words: list[dict], start_ms: int, end_ms: int) -> str:
    return " ".join(w["text"] for w in words if start_ms <= w["start"] <= end_ms)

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
        chapters = transcript_result["chapters"]
        words = transcript_result["words"]

        if chapters:
            chapter_results = []
            for i, chapter in enumerate(chapters):
                print(f"[worker] processing chapter {i + 1}/{len(chapters)}: {chapter['headline']}")

                chapter_transcript = get_chapter_text(words, chapter["start_ms"], chapter["end_ms"])

                chapter_visual = None
                if is_video:
                    chapter_frames_dir = os.path.join(tmp_dir, f"frames_ch{i}")
                    chapter_frame_paths = extract_keyframes(
                        raw_file, chapter_frames_dir,
                        start_ms=chapter["start_ms"],
                        end_ms=chapter["end_ms"],
                    )
                    if chapter_frame_paths:
                        print(f"[worker] analyzing {len(chapter_frame_paths)} frames for chapter {i + 1}...")
                        chapter_visual = extract_visual_content(chapter_frame_paths)

                chapter_results.append(generate_chapter_notes(
                    headline=chapter["headline"],
                    transcript=chapter_transcript,
                    visual_content=chapter_visual,
                ))

            notes = {
                "notes": "\n\n".join(r["notes"] for r in chapter_results),
                "flashcards": [card for r in chapter_results for card in r["flashcards"]],
            }
        else:
            print(f"[worker] no chapters detected, generating notes from full transcript...")
            visual_content = None
            if is_video:
                frames_dir = os.path.join(tmp_dir, "frames")
                frame_paths = extract_keyframes(raw_file, frames_dir)
                if frame_paths:
                    print(f"[worker] analyzing {len(frame_paths)} frames...")
                    visual_content = extract_visual_content(frame_paths)
            notes = generate_notes(transcript_text, visual_content)

        supabase.table("uploads").update({
            "status": "done",
            "transcript": transcript_text,
            "notes": notes["notes"],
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
