"""Generate a video through the public Hugging Face Gradio Space.

The actual model runs on the Space's hosted compute, not on the GitHub runner.
The public Space may queue, sleep, change API, or enforce shared free quotas.
"""
import os
import shutil
from pathlib import Path
from urllib.request import urlretrieve

from gradio_client import Client

SPACE = "multimodalart/self-forcing"
API = "/video_generation_handler_streaming"
OUT = Path("output/video.mp4")


def find_video(value):
    """Find a video path/URL in Gradio's nested return value."""
    if isinstance(value, dict):
        # Gradio VideoData commonly has a filepath in 'video' or 'path'.
        for key in ("video", "path", "url"):
            if key in value:
                found = find_video(value[key])
                if found:
                    return found
        for item in value.values():
            found = find_video(item)
            if found:
                return found
    elif isinstance(value, (tuple, list)):
        for item in value:
            found = find_video(item)
            if found:
                return found
    elif isinstance(value, str) and value.strip():
        return value
    return None


def main():
    prompt = os.environ.get("VIDEO_PROMPT", "").strip()
    if not prompt:
        raise SystemExit("VIDEO_PROMPT is empty. Supply a scene description in Actions.")
    fps = float(os.environ.get("VIDEO_FPS", "15"))
    seed = float(os.environ.get("VIDEO_SEED", "-1"))
    if not 1 <= fps <= 30:
        raise SystemExit("VIDEO_FPS must be between 1 and 30.")

    print(f"Connecting to {SPACE}")
    client = Client(SPACE, verbose=True)
    print(f"Submitting generation request at {fps:g} FPS (seed={seed:g})")
    result = client.predict(
        prompt=prompt,
        seed=seed,
        fps=fps,
        api_name=API,
    )
    print("Generation response received.")
    print("Response type:", type(result).__name__)

    candidate = find_video(result)
    if not candidate:
        raise RuntimeError(f"No video file was returned. Raw response: {result!r}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    source = Path(candidate)
    if source.is_file():
        shutil.copy2(source, OUT)
    elif candidate.startswith(("https://", "http://")):
        urlretrieve(candidate, OUT)
    else:
        raise RuntimeError(f"Returned video path does not exist: {candidate}")

    if not OUT.exists() or OUT.stat().st_size < 1024:
        raise RuntimeError("The returned MP4 is missing or unexpectedly small.")
    print(f"SUCCESS: {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
