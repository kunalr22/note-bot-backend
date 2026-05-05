import os
import assemblyai as aai
from dotenv import load_dotenv

load_dotenv()

aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")

def transcribe(audio_path: str) -> dict:
    config = aai.TranscriptionConfig(
        speech_models=["universal-2"],
        # speaker_labels=True,
        auto_chapters=True,
    )

    transcriber = aai.Transcriber()
    transcript = transcriber.transcribe(audio_path, config=config)

    if transcript.status == aai.TranscriptStatus.error:
        raise Exception(f"Transcription failed: {transcript.error}")

    chapters = []
    if transcript.chapters:
        chapters = [
            {
                "start_ms": c.start,
                "end_ms": c.end,
                "headline": c.headline,
                "summary": c.summary,
            }
            for c in transcript.chapters
        ]

    words = [
        {"text": w.text, "start": w.start, "end": w.end}
        for w in (transcript.words or [])
    ]

    return {
        "text": transcript.text,
        "chapters": chapters,
        "words": words,
    }
