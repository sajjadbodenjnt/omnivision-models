#!/usr/bin/env python3
"""Token-free public Hugging Face text-to-video generation on a CPU runner."""
import json, os, subprocess, time
from pathlib import Path

import torch
from diffusers import TextToVideoSDPipeline
from diffusers.utils import export_to_video

MODEL = "damo-vilab/text-to-video-ms-1.7b"
PROMPT = os.environ.get("VIDEO_PROMPT", "").strip()
OUT = Path("output/public-model-video.mp4")

def main():
    if not PROMPT:
        raise SystemExit("VIDEO_PROMPT is empty.")
    # GitHub's standard free runner has CPU/RAM, not a CUDA GPU.
    torch.set_num_threads(min(4, os.cpu_count() or 4))
    torch.set_grad_enabled(False)
    print(f"Downloading public model {MODEL}; no access token is used.", flush=True)
    pipe = TextToVideoSDPipeline.from_pretrained(
        MODEL,
        torch_dtype=torch.float32,
        safety_checker=None,
    )
    pipe = pipe.to("cpu")
    pipe.enable_attention_slicing()
    pipe.enable_vae_slicing()
    generator = torch.Generator(device="cpu").manual_seed(20261218)

    print("Generating 16 frames at 256x256 with 20 inference steps on CPU...", flush=True)
    started = time.time()
    result = pipe(
        prompt=PROMPT,
        negative_prompt="cartoon, illustration, abstract noise, distorted anatomy, deformed hands, flicker, blurry, weapons, harmful payloads, attack, targeting, object striking, covert surveillance, evasion",
        num_frames=16,
        height=256,
        width=256,
        num_inference_steps=20,
        guidance_scale=9.0,
        generator=generator,
    )
    frames = result.frames[0]
    if len(frames) != 16:
        raise RuntimeError(f"Expected 16 frames, got {len(frames)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    export_to_video(frames, str(OUT), fps=8)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=codec_name,width,height,avg_frame_rate",
         "-show_entries", "format=duration,size", "-of", "json", str(OUT)],
        check=True, capture_output=True, text=True
    )
    meta = json.loads(probe.stdout)
    streams = meta.get("streams", [])
    duration = float(meta.get("format", {}).get("duration", 0))
    if not streams or duration <= 0 or OUT.stat().st_size < 20000:
        raise RuntimeError("MP4 validation failed.")
    summary = {
        "model": MODEL, "token_required": False,
        "inference_device": "CPU", "inference_steps": 20,
        "frames": len(frames), "duration_seconds": duration,
        "size_bytes": OUT.stat().st_size, "stream": streams[0],
        "elapsed_seconds": round(time.time() - started, 1),
        "quality_note": "Technical MP4 validation only; visual frame inspection is still required."
    }
    Path("output/generation-report.json").write_text(json.dumps(summary, indent=2))
    print("PUBLIC_MODEL_VIDEO_READY=" + json.dumps(summary), flush=True)

if __name__ == "__main__":
    main()
