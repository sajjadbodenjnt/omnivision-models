# Coded Video Engine

This engine creates a short, coherent procedural 3D animation using Blender Python and FFmpeg. It is designed for a CPU-only GitHub runner and needs no API token. Optional TinyLlama 1.1B can draft a storyboard, but deterministic procedural scene generation is the reliable render path. The sample scene is a civilian quadcopter product demonstration in a safety cage. It is a 3D animation, not photorealistic camera footage or an Omni/Flash-scale generative model.

Run GitHub Actions -> Prompt-to-Video Coding Engine -> Run workflow. Enter a prompt. Keep the optional LLM disabled for the first test. Download `coded-video-engine-output` after successful MP4 validation.
