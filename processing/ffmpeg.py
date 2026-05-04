import subprocess
import os

# Strip audio track from video file as mp3
def extract_audio(video_path: str, output_path: str):
    subprocess.run([
        "ffmpeg", "-i", video_path,
        "-vn",
        "-acodec", "libmp3lame",
        "-q:a", "4",
        output_path,
        "-y"
    ], check=True, capture_output=True)

def extract_keyframes(video_path: str, output_dir: str) -> list[str]:
    os.makedirs(output_dir, exist_ok=True)

    subprocess.run([
        "ffmpeg", "-i", video_path,
        "-vf", "select='gt(scene,0.15)',scale=1280:-1",
        "-vsync", "vfr",
        "-frame_pts", "1",
        f"{output_dir}/frame_%08d.jpg",
        "-y",
    ], check=True, capture_output=True)

    frames = sorted([
        os.path.join(output_dir, f)
        for f in os.listdir(output_dir)
        if f.endswith(".jpg")
    ])

    return frames