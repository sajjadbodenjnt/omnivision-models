# OmniVision Models — Village Video Lab

A GitHub-controlled video generation workflow that calls a public Hugging Face Gradio Space.

## Send an idea to generate
The easiest way is to tell the project owner (ChatGPT) the scene you want. The prompt is saved as `video_prompt.txt`; pushing that file automatically starts **Generate AI village video**.

You can also run it manually:
1. Open **Actions**.
2. Select **Generate AI village video**.
3. Press **Run workflow** and enter a prompt.
4. Open the completed run and download the **omnivision-generated-video** artifact. It contains `video.mp4`.

## How it works
- GitHub Actions receives the prompt and calls the public Space `multimodalart/self-forcing`.
- The video model runs on the Space's hosted compute; GitHub's runner is only the controller.
- The workflow uploads the returned MP4 as a GitHub Actions artifact for 7 days.
- The Space API was inspected successfully. Its video endpoint accepts a prompt, seed and playback FPS.

## Important limits
- This is a text-to-video endpoint. It does not guarantee accurate Bengali lip-sync, dialogue audio, or exact human hand/face movement in every result.
- The public Space can sleep, queue, change its API, or limit free shared GPU usage. A successful workflow setup does not guarantee every generation succeeds.
- GitHub-hosted runners do not provide the dedicated GPU needed to run large video models locally.
- Never put passwords or access tokens in the prompt or repository.

Target Space: https://huggingface.co/spaces/multimodalart/self-forcing
