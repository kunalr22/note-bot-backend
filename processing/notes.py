from google import genai
from google.genai import types
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

CHAPTER_PROMPT = """You are an expert university note-taker. Given a chapter from a lecture, produce structured study notes for that chapter only.

Output a JSON object with exactly these fields:
{{
  "notes": "structured markdown notes with bullet points and **bolded** key terms",
  "flashcards": [
    {{"front": "question", "back": "answer"}}
  ]
}}

Guidelines:
- notes must cover everything mentioned in the transcript for this chapter — do not omit any concept
- augment with any relevant content from slides where provided
- flashcards: include 0-3 cards only for the most distinctly testable concepts; omit if nothing stands out
- for equations use LaTeX notation wrapped in $ signs

Chapter: {headline}

Transcript:
{transcript}

{slide_section}"""

FALLBACK_PROMPT = """You are an expert university note-taker. Given a lecture transcript and optionally slide content, produce comprehensive study notes.

Output a JSON object with exactly these fields:
{{
  "notes": "full structured markdown notes with ## headers per topic, bullet points, and **bolded** key terms",
  "flashcards": [
    {{"front": "question", "back": "answer"}},
    ...
  ]
}}

Guidelines:
- notes must cover all topics mentioned in the transcript — do not omit any concept
- augment with any relevant content from slides where provided
- flashcards should have 10-20 cards covering the most testable concepts
- for equations use LaTeX notation wrapped in $ signs

Transcript:
{transcript}

{slide_section}"""


def generate_chapter_notes(headline: str, transcript: str, visual_content: str | None = None) -> dict:
    slide_section = f"Slide Content:\n{visual_content}" if visual_content else ""
    prompt = CHAPTER_PROMPT.format(
        headline=headline,
        transcript=transcript,
        slide_section=slide_section,
    )
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def generate_notes(transcript: str, visual_content: str | None = None) -> dict:
    slide_section = f"Slide Content:\n{visual_content}" if visual_content else ""
    prompt = FALLBACK_PROMPT.format(
        transcript=transcript,
        slide_section=slide_section,
    )
    response = client.models.generate_content(
        model="gemini-3.1-pro-preview",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)
