from gradio_client import Client
import json

SPACE = "multimodalart/self-forcing"
print(f"Connecting to public Hugging Face Space: {SPACE}")
try:
    client = Client(SPACE, verbose=False)
    api = client.view_api(return_format="dict")
    print("\nSpace is reachable. Current API schema:")
    print(json.dumps(api, indent=2, ensure_ascii=False, default=str))
    print("\nThis is an inspection step only. Generation is intentionally not attempted "
          "until the live endpoint inputs are verified.")
except Exception as exc:
    print(f"Could not inspect Space: {type(exc).__name__}: {exc}")
    raise
