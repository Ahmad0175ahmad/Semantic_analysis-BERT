from huggingface_hub import HfApi
import os

api = HfApi()
REPO_ID = "itsahmad0175/bert-sentiment-imdb"

api.create_repo(repo_id=REPO_ID, repo_type="model", exist_ok=True)

# Upload small files first
small_files = ["config.json", "tokenizer_config.json",
               "vocab.txt", "special_tokens_map.json",
               "tokenizer.json"]

for f in small_files:
    path = f"./app/model/{f}"
    if os.path.exists(path):
        api.upload_file(
            path_or_fileobj=path,
            path_in_repo=f,
            repo_id=REPO_ID,
            repo_type="model"
        )
        print(f"{f} ✅")

# Upload big file with increased timeout
from huggingface_hub import constants
constants.HF_HUB_DOWNLOAD_TIMEOUT = 900  # 15 minutes timeout

print("Uploading model.safetensors — do not close terminal...")
api.upload_file(
    path_or_fileobj="./app/model/model.safetensors",
    path_in_repo="model.safetensors",
    repo_id=REPO_ID,
    repo_type="model"
)
print("model.safetensors ✅")
print("All done ✅")