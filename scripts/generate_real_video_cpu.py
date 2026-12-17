#!/usr/bin/env python3
"""Low-memory CPU-only text-to-video attempt for a civilian educational scene.
This uses a real diffusion video model, not the vector animation renderer.
"""
import os, shutil, subprocess, sys, time
from pathlib import Path

import torch
from diffusers import TextToVideoSDPipeline
from diffusers.utils import export_to_video

MODEL_ID = "damo-vilab/text-to-video-ms-1.7b"
OUT = Path("output/real-ai-drone-video.mp4")

DEFAULT_PROMPT = (
    "Photorealistic live-action documentary footage in a real hobby workshop. "
    "An adult hobbyist carefully demonstrates a small civilian camera quadcopter, "
    "showing close-up shots of hands arranging a lightweight frame and commercially "
    "available components on a workbench, safety glasses, propeller guards, and "
    "checking the manufacturer's manual. Cut to a controlled indoor test area with "
    "a protective safety net; the small unarmed drone slowly hovers while the operator "
    "stands nearby holding a controller. Natural human motion, authentic tools, "
    "documentary camera, realistic lighting, believable physical appearance. "
    "Strictly civilian and non-weaponized: no weapons, payloads, attack, targeting, "
    "surveillance, evasion, or dangerous autonomous flight."
)

def main():
    prompt = os.environ.get("VIDEO_PROMPT", "").strip() or DEFAULT_PROMPT
    threads = min(4, os.cpu_count() or 4)
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    print(f"CPU threads: {threads}", flush=True)
    print(f"RAM total/available (kB):", flush=True)
    try:
        print(Path("/proc/meminfo").read_text().splitlines()[:5], flush=True)
    except Exception:
        pass
    print(f"Loading real video model: {MODEL_ID}", flush=True)
    print("This is CPU-only inference; it may take a long time.", flush=True)
    pipe = TextToVideoSDPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float32,
        use_safetensors=True,
        low_cpu_mem_usage=True,
    )
    pipe = pipe.to("cpu")
    pipe.enable_attention_slicing()
    if hasattr(pipe, "enable_vae_slicing"):
        pipe.enable_vae_slicing()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    print("Starting model inference: 256x256, 16 frames, 4 denoising steps.", flush=True)
    result = pipe(
        prompt,
        height=256,
        width=256,
        num_frames=16,
        num_inference_steps=4,
        guidance_scale=7.0,
        generator=torch.Generator(device="cpu").manual_seed(20261217),
    )
    frames = result.frames[0]
    export_to_video(frames, str(OUT), fps=8)
    elapsed = time.time() - started
    if not OUT.exists() or OUT.stat().st_size < 10_000:
        raise RuntimeError("The AI model did not produce a valid MP4.")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(OUT)],
        capture_output=True, text=True, check=True
    )
    print(f"AI_VIDEO_READY={OUT} SIZE_BYTES={OUT.stat().st_size} "
          f"DURATION={probe.stdout.strip()} ELAPSED_SECONDS={elapsed:.1f}", flush=True)

if __name__ == "__main__":
    main()
