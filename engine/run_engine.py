#!/usr/bin/env python3
"""Prompt-to-video engine for CPU-only GitHub runners.

Creates a coherent procedural 3D educational short using Blender, with optional
small local LLM storyboard planning. It does not pretend to be photorealistic
text-to-video diffusion. The deterministic 3D path is the reliable fallback.
"""
import json, os, re, subprocess, sys, time
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/"output"
OUT.mkdir(exist_ok=True)
PROMPT=os.environ.get("VIDEO_PROMPT","A cinematic educational demonstration of a small civilian quadcopter in a clean workshop.")
USE_LLM=os.environ.get("USE_SMALL_LLM","false").lower()=="true"

def storyboard():
    shots=[
      {"name":"Establishing shot","description":"Slow camera move across a clean, softly lit hobby workshop; a small civilian quadcopter rests on a workbench."},
      {"name":"Detail shot","description":"Camera moves closer to the quadcopter; guarded propellers and frame are clearly visible."},
      {"name":"Safe motion shot","description":"The quadcopter rises gently and hovers in place inside a clearly marked indoor safety area."}
    ]
    if USE_LLM:
      try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import torch
        model_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0"
        print("Loading optional small local planner...",flush=True)
        tok=AutoTokenizer.from_pretrained(model_id)
        model=AutoModelForCausalLM.from_pretrained(model_id,torch_dtype=torch.float32,low_cpu_mem_usage=True)
        prompt=f"Create a concise safe 3-shot storyboard for this civilian video prompt. Do not include weapons, attacks or dangerous actions. Prompt: {PROMPT}"
        inp=tok(prompt,return_tensors="pt")
        with torch.inference_mode():
          out=model.generate(**inp,max_new_tokens=140,do_sample=False)
        generated=tok.decode(out[0][inp["input_ids"].shape[1]:],skip_special_tokens=True)
        (OUT/"llm-storyboard.txt").write_text(generated,encoding="utf-8")
        del model,tok,inp,out
        import gc; gc.collect()
        print("Small LLM storyboard generated.",flush=True)
      except Exception as e:
        print("Optional LLM unavailable; using deterministic storyboard:",repr(e),flush=True)
    return {"prompt":PROMPT,"shots":shots,"method":"procedural 3D scene plan; optional TinyLlama planner","note":"Visuals are procedural 3D animation, not real-camera footage."}

def main():
    plan=storyboard()
    (OUT/"storyboard.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
    # Blender runs its own Python and renders a self-contained scene.
    cmd=["blender","-b","--python","engine/blender_scene.py","--","--output",str(OUT/"engine-video.mp4"),"--prompt",PROMPT]
    print("Launching Blender procedural video renderer...",flush=True)
    subprocess.run(cmd,check=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-show_entries","stream=codec_name,width,height,avg_frame_rate","-of","json",str(OUT/"engine-video.mp4")],check=True,capture_output=True,text=True)
    meta=json.loads(probe.stdout)
    if not meta.get("streams") or float(meta.get("format",{}).get("duration",0))<=0:
      raise RuntimeError("Video validation failed.")
    report={"status":"rendered","file":"output/engine-video.mp4","metadata":meta,"visual_type":"procedural 3D animation","photorealistic":False,"prompt":PROMPT}
    (OUT/"engine-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("VIDEO_ENGINE_READY="+json.dumps(report),flush=True)

if __name__=="__main__": main()
