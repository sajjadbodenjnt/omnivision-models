# AI Video Generation Agent

This repository includes a seven-stage prompt-to-video orchestration workflow.

## Run it

1. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
2. Add a secret named `HF_TOKEN` containing a Hugging Face user access token with **Inference Providers** permission.
3. Confirm that the Hugging Face account has usable Inference Providers credits / access for the selected model.
4. Open **Actions → AI Video Generation Agent (Hosted Inference) → Run workflow**.
5. Enter a prompt and run. Download the `ai-video-agent-output` artifact when the job succeeds.

## Honest compute model

The free public-repository `ubuntu-latest` runner is a 4-vCPU / 16-GB-RAM CPU machine, not a GPU server. This workflow uses GitHub Actions for orchestration and calls a hosted inference provider for actual video generation. Provider access and credits are separate from GitHub's free runner. The workflow fails clearly if the token or provider access is missing; it never substitutes a slideshow or claims a failed render is a video.

## Stages

1. Text input
2. Prompt normalization and safety
3. Storyboard planning
4. Keyframe planning (inside the video model)
5. Hosted video generation
6. Audio/lip-sync status (separate optional feature; not falsely marked complete)
7. MP4 validation and artifact export

See `VIDEO_AGENT_PLAN.md` for the architecture and `video_prompt.txt` for the sample civilian educational prompt.
