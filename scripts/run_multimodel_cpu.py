#!/usr/bin/env python3
"""Token-free multi-model CPU video agent: TinyLlama planner + AnimateDiff motion."""
import gc, json, os, subprocess, time
from pathlib import Path

import torch
from PIL import Image

PROMPT = os.environ.get("VIDEO_PROMPT", "").strip()
OUT = Path("output")
MODEL_LLM = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
MODEL_SD = "runwayml/stable-diffusion-v1-5"
MODEL_MOTION = "guoyww/animatediff-motion-adapter-v1-5-2"
MODEL_LCM = "latent-consistency/lcm-lora-sdv1-5"

def run_planner(prompt):
    from transformers import AutoTokenizer, AutoModelForCausalLM
    print("STAGE 1/5: Loading public TinyLlama planner (no token)...", flush=True)
    tok = AutoTokenizer.from_pretrained(MODEL_LLM)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_LLM, torch_dtype=torch.float32, low_cpu_mem_usage=True
    )
    messages = [
        {"role":"system","content":"You are a concise film storyboard planner. Create a safe, civilian, non-weaponized short video plan. Return 3 shots, each with camera framing, subject action, environment and continuity. Do not add harmful actions."},
        {"role":"user","content":prompt}
    ]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model.generate(**inputs, max_new_tokens=180, do_sample=False, repetition_penalty=1.08)
    plan = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    del model, tok, inputs, out
    gc.collect()
    return plan or "Shot 1: workshop wide shot. Shot 2: safe close-up of civilian drone. Shot 3: supervised indoor safety-cage hover."

def main():
    if not PROMPT:
        raise SystemExit("VIDEO_PROMPT is empty.")
    OUT.mkdir(exist_ok=True)
    torch.set_num_threads(min(4, os.cpu_count() or 4))
    torch.set_grad_enabled(False)
    started = time.time()
    report = {
        "agent": "Token-free multi-model CPU video agent",
        "token_required": False,
        "runner": "GitHub-hosted ubuntu-latest CPU; no CUDA GPU assumed",
        "models": {"planner": MODEL_LLM, "base_image_model": MODEL_SD,
                   "motion_adapter": MODEL_MOTION, "speed_lora": MODEL_LCM},
        "stages": []
    }

    plan = run_planner(PROMPT)
    (OUT/"storyboard.txt").write_text(plan, encoding="utf-8")
    report["stages"].append({"name":"prompt_analysis_and_storyboard","status":"completed","model":MODEL_LLM})
    print("STORYBOARD:\n"+plan, flush=True)

    print("STAGE 2/5: Releasing planner memory before loading diffusion models...", flush=True)
    gc.collect()
    from diffusers import AnimateDiffPipeline, MotionAdapter, LCMScheduler
    print("STAGE 3/5: Loading Stable Diffusion 1.5 + AnimateDiff + LCM adapter...", flush=True)
    adapter = MotionAdapter.from_pretrained(MODEL_MOTION, torch_dtype=torch.float32)
    pipe = AnimateDiffPipeline.from_pretrained(
        MODEL_SD, motion_adapter=adapter, torch_dtype=torch.float32,
        safety_checker=None, requires_safety_checker=False
    )
    pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
    pipe.load_lora_weights(MODEL_LCM, adapter_name="lcm")
    pipe.set_adapters(["lcm"], adapter_weights=[1.0])
    pipe = pipe.to("cpu")
    pipe.enable_attention_slicing("max")
    pipe.enable_vae_slicing()
    pipe.enable_vae_tiling()

    # Low-resolution, short clip is intentional for 16-GB CPU-only constraints.
    seed = 20261218
    generator = torch.Generator(device="cpu").manual_seed(seed)
    safe_prompt = (
        PROMPT + ". Photorealistic documentary cinematography, coherent subject, "
        "natural continuous motion, stable camera, realistic lighting, consistent scene. "
        "Civilian educational demonstration only."
    )
    negative = (
        "cartoon, anime, illustration, abstract noise, static collage, multiple panels, "
        "deformed anatomy, extra limbs, malformed hands, flicker, blurry, low quality, "
        "weapons, attack, targeting, harmful payload, object striking, covert surveillance"
    )
    print("STAGE 4/5: Generating 8 animated frames at 256x256, 4 LCM steps on CPU. This may take a long time...", flush=True)
    result = pipe(
        prompt=safe_prompt,
        negative_prompt=negative,
        num_frames=8,
        height=256,
        width=256,
        num_inference_steps=4,
        guidance_scale=1.5,
        generator=generator,
    )
    frames = result.frames[0]
    if len(frames) != 8:
        raise RuntimeError(f"Expected 8 generated frames; got {len(frames)}")
    for i in (0, 3, 7):
        frames[i].save(OUT/f"sample-frame-{i+1:02d}.png")
    del pipe, adapter, result
    gc.collect()

    print("STAGE 5/5: Encoding MP4 with FFmpeg...", flush=True)
    from diffusers.utils import export_to_video
    mp4 = OUT/"multi-model-ai-video.mp4"
    export_to_video(frames, str(mp4), fps=4)
    probe = subprocess.run(
        ["ffprobe","-v","error","-select_streams","v:0",
         "-show_entries","stream=codec_name,width,height,avg_frame_rate",
         "-show_entries","format=duration,size","-of","json",str(mp4)],
        check=True, capture_output=True, text=True
    )
    meta=json.loads(probe.stdout)
    stream=meta.get("streams",[])
    duration=float(meta.get("format",{}).get("duration",0))
    if not stream or duration <= 0 or mp4.stat().st_size < 15000:
        raise RuntimeError("MP4 validation failed.")
    report["stages"].extend([
        {"name":"image_and_motion_generation","status":"completed","base":MODEL_SD,"motion":MODEL_MOTION,"lcm":MODEL_LCM},
        {"name":"audio_and_lipsync","status":"not_run","reason":"No verified Bengali CPU voice model configured; no fake narration added."},
        {"name":"mp4_render_and_probe","status":"completed"}
    ])
    report["output"]={"file":str(mp4),"bytes":mp4.stat().st_size,"duration_seconds":duration,
                      "video_stream":stream[0],"frames":len(frames),"fps":4,
                      "elapsed_seconds":round(time.time()-started,1),
                      "quality_note":"Technical validation only. Inspect sample-frame PNGs before claiming visual quality."}
    (OUT/"generation-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("MULTIMODEL_VIDEO_READY="+json.dumps(report["output"]),flush=True)

if __name__=="__main__":
    main()
