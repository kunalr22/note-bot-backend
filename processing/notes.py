from google import genai
from google.genai import types
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

NOTES_PROMPT = """You are an expert university note-taker. Given a lecture transcript and optionally slide content, produce comprehensive study notes.

Output a JSON object with exactly these fields:
{{
  "summary": "3-5 sentence executive summary of the entire lecture",
  "notes": "full structured markdown notes with ## headers per topic, bullet points, and **bolded** key terms",
  "key_terms": [
    {{"term": "term name", "definition": "concise definition"}},
    ...
  ],
  "flashcards": [
    {{"front": "question", "back": "answer"}},
    ...
  ]
}}

Guidelines:
- notes should be thorough enough to study from without watching the lecture
- key_terms should include 8-15 important concepts, formulas, or definitions
- flashcards should have 10-20 cards covering the most testable concepts
- for equations use LaTeX notation wrapped in $ signs

Transcript:
{transcript}

{slide_section}"""


def generate_notes(transcript: str, visual_content: str | None = None) -> dict:
    slide_section = f"Slide Content:\n{visual_content}" if visual_content else ""

    prompt = NOTES_PROMPT.format(
        transcript=transcript,
        slide_section=slide_section,
    )

    response = client.models.generate_content(
        model="gemini-3.1-pro-preview",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )

    return json.loads(response.text)