"""Download the real model files from Hugging Face into recommender_api/.

Used by the Docker build. In a plain git clone the .pkl files are tiny Git LFS
pointers, so this overwrites them with the real files.
"""

import os
import shutil
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

REPO_ID = "GaurabPrasai/movie"
REPO_TYPE = "model"  # change to "dataset" if the files live in a dataset repo
DEST = Path(__file__).resolve().parent.parent / "recommender_api"

# Minimum sane sizes in bytes. An LFS pointer is about 130 bytes.
MIN_BYTES = {"movies.pkl": 10_000, "similarity.pkl": 50_000_000}


def main() -> int:
    token = os.environ.get("HF_TOKEN") or None  # only needed for private repos
    for name, minimum in MIN_BYTES.items():
        print(f"Downloading {name} from {REPO_ID} ...", flush=True)
        cached = hf_hub_download(
            repo_id=REPO_ID, filename=name, repo_type=REPO_TYPE, token=token
        )
        target = DEST / name
        shutil.copyfile(cached, target)
        size = target.stat().st_size
        print(f"  -> {target} ({size:,} bytes)")
        if size < minimum:
            print(f"ERROR: {name} is only {size} bytes, expected >= {minimum}.")
            return 1
    print("Model files ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
