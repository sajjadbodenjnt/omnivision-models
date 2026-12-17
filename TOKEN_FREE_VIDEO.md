# Token-free video generation

Run **Actions → Token-Free Public AI Video Generator → Run workflow**. No Hugging Face token or API key is used. The workflow downloads the public `damo-vilab/text-to-video-ms-1.7b` model and runs it on the GitHub-hosted CPU runner. This is very slow and may still produce weak visuals; 16 GB RAM is not a GPU. The workflow exports an MP4 and technical report only if generation and ffprobe validation succeed. Visual quality must be checked separately.
