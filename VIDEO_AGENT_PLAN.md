# AI Video Generation Agent

This repository is being developed as a prompt-driven video-generation agent for GitHub Actions.

## Intended seven-stage pipeline

1. **Speech and text input** — accept a typed prompt; optional speech transcription can be added as a separate, testable module.
2. **Prompt understanding and expansion** — normalize the request, preserve the user's language, and apply safety constraints.
3. **Storyboard planning** — split the prompt into short scenes with shot descriptions and continuity notes.
4. **Frame generation** — call a real image-generation backend for keyframes.
5. **Motion/video generation** — use a genuine text/image-to-video model to animate the keyframes.
6. **Audio and lip-sync** — optionally generate narration and synchronize it; this is a separate stage, not assumed to exist.
7. **Rendering and validation** — encode MP4, then verify duration, dimensions, frame count, and that sampled frames are meaningful before publishing an artifact.

## Important hardware and model reality

The diagram's model names and claimed combined size of about 495 MB are **not verified model packages**. A collection of small speech, language, image, and video models does not automatically become a capable video generator. In particular, a 1.7-billion-parameter video diffusion model is not a 495 MB complete pipeline.

The standard free GitHub-hosted Ubuntu runner provides CPU/RAM resources but **does not provide a CUDA GPU**. 16 GB RAM is not a substitute for GPU compute. The earlier CPU run of `damo-vilab/text-to-video-ms-1.7b` produced a 2-second MP4 whose sampled frames were visibly incoherent. That run is a failed quality test, not a usable video.

## Current status

- The existing workflow can be manually dispatched with a text prompt and stores the generated MP4 as a GitHub Actions artifact.
- The previous CPU backend is retained as an experiment only; do not describe its output as photorealistic or successful without inspecting sampled frames.
- A reliable high-quality backend requires access to a compatible GPU inference service or a self-hosted GPU runner. Any API token must be stored as a GitHub Actions secret, never committed to the repository.
- The pipeline must fail clearly when the backend/hardware is unavailable or the output fails validation. It must not silently substitute a slideshow or abstract animation and call it generated live-action video.

## Current demonstration prompt

See `video_prompt.txt`. It requests a safe, non-weaponized civilian drone demonstration in a supervised indoor safety cage.
