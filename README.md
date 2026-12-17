# OmniVision Models — Village Video Lab

A GitHub Actions starter for testing free hosted AI video-generation Spaces from a public repository.

## Important limits
- GitHub-hosted `ubuntu-latest` runners provide CPU/RAM, not a dedicated NVIDIA GPU.
- This repository does **not** claim that GitHub Actions alone can run Wan2.x locally.
- The workflow below checks the public Hugging Face Space and prints its Gradio API schema. It does not pretend to generate a video.
- Actual generation depends on the Space being online, its current API, and available shared ZeroGPU quota. Free availability is not guaranteed.

## Target scene
A realistic rural Bangladeshi courtyard: a mother and young son talk naturally in Bengali; natural facial, lip and hand motion; leaves sway, pond ripples and birds move. Target duration: about 5–15 seconds.

## Run
1. Open the **Actions** tab.
2. Select **Inspect hosted video model**.
3. Press **Run workflow**.
4. Open the run log and inspect the Space/API information.

Target public Space: https://huggingface.co/spaces/multimodalart/self-forcing

No Hugging Face token is stored in this repository. Do not commit passwords or access tokens.
