from google import genai
from google.genai import types
import base64
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

BATCH_SIZE = 20

EXTRACT_PROMPT = """For each slide image provided, extract:
- All visible text (headings, bullet points, labels)
- Any equations or formulas (use LaTeX notation)
- Brief description of any diagrams, charts, or figures

Format as:
## Slide N
[extracted content]

Only include slides with meaningful academic content."""

def _encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")

def _analyze_batch(frame_paths: list[str], slide_offset: int = 0) -> str:
    contents = []
    for i, path in enumerate(frame_paths):
        contents.append(f"Slide {slide_offset + i + 1}:")
        contents.append(types.Part.from_bytes(
            data=base64.b64decode(_encode_image(path)),
            mime_type="image/jpeg",
        ))
    contents.append(EXTRACT_PROMPT)

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=contents,
    )
    return response.text

def extract_visual_content(frame_paths: list[str]) -> str:
    if not frame_paths:
        return ""

    results = []
    for i in range(0, len(frame_paths), BATCH_SIZE):
        batch = frame_paths[i:i + BATCH_SIZE]
        results.append(_analyze_batch(batch, slide_offset=i))

    return "\n\n".join(results)
