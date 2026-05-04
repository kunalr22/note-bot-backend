from google import genai
from google.genai import types
import base64
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")

def extract_visual_content(frame_paths: list[str]) -> str:
    if not frame_paths:
        return ""

    frames_to_process = frame_paths[:20]

    contents = []
    for i, path in enumerate(frames_to_process):
        contents.append(f"Slide {i + 1}:")
        contents.append(types.Part.from_bytes(
            data=base64.b64decode(encode_image(path)),
            mime_type="image/jpeg",
        ))

    contents.append("""For each slide image provided, extract:
- All visible text (headings, bullet points, labels)
- Any equations or formulas (use LaTeX notation)
- Brief description of any diagrams, charts, or figures

Format as:
## Slide N
[extracted content]

Only include slides with meaningful academic content.""")

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=contents,
    )

    return response.text