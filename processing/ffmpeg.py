import subprocess
import os

def extract_audio(video_path: str, output_path: str):
    subprocess.run([
        "ffmpeg", "-i", video_path,
        "-vn",
        "-acodec", "libmp3lame",
        "-q:a", "4",
        output_path,
        "-y"
    ], check=True, capture_output=True)

def extract_keyframes(video_path: str, output_dir: str, start_ms: int = None, end_ms: int = None) -> list[str]:
    os.makedirs(output_dir, exist_ok=True)

    cmd = ["ffmpeg"]

    if start_ms is not None:
        cmd += ["-ss", str(start_ms / 1000)]

    cmd += ["-i", video_path]

    if start_ms is not None and end_ms is not None:
        duration_s = (end_ms - start_ms) / 1000
        cmd += ["-t", str(duration_s)]
    else:
        duration_s = None

    # 1 frame per 90s, minimum 2, maximum 15
    if duration_s is not None:
        n_frames = max(2, min(15, int(duration_s / 90)))
        interval = duration_s / n_frames
    else:
        interval = 90

    cmd += [
        "-vf", f"fps=1/{interval:.2f},scale=1280:-1",
        f"{output_dir}/frame_%08d.jpg",
        "-y",
    ]

    subprocess.run(cmd, check=True, capture_output=True)

    return sorted([
        os.path.join(output_dir, f)
        for f in os.listdir(output_dir)
        if f.endswith(".jpg")
    ])
