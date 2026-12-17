# 16-GB CPU Multi-Model Video Agent

## Pipeline
1. TinyLlama 1.1B Chat (public model, no token) interprets the prompt and drafts a three-shot storyboard.
2. The planner is unloaded and Python garbage collection runs before diffusion models are loaded.
3. Stable Diffusion 1.5 + AnimateDiff motion adapter + LCM LoRA generate a short animated clip.
4. FFmpeg encodes the frames to MP4.
5. ffprobe validates the video stream, dimensions, duration and file size. Sample frames are uploaded for visual inspection.

## CPU constraints
This is a low-resolution experiment: 256x256, 8 frames, 4 LCM steps, 4 FPS. The standard GitHub-hosted runner is CPU-only; this workflow does not assume a GPU. CPU inference can be extremely slow or exceed the runner's memory/time limit. A successful ffprobe check is technical validation, not proof of visual quality.

## Audio
No Bengali narration is claimed. A voice model should be added only after its Bengali voice availability and CPU performance are verified.

## Run
GitHub Actions -> Multi-Model CPU Video Agent (16GB RAM) -> Run workflow. No Hugging Face token is required for the public model repositories.
