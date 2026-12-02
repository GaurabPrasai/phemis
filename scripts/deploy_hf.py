#!/usr/bin/env python3
"""Stage Phemis and upload it to a Hugging Face Docker Space.

Usage:
    export HF_TOKEN=hf_...
    python scripts/deploy_hf.py                  # upload
    python scripts/deploy_hf.py --stage-only     # just build the folder (for docker tests)

Requires: pip install -U huggingface_hub
"""

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPACE_ID = os.environ.get("HF_SPACE_ID", "GaurabPrasai/phemis")

IGNORE = shutil.ignore_patterns(
    "venv", ".venv", "node_modules", "__pycache__", "*.pyc", ".git", ".env",
    ".env.*", "db.sqlite3", "staticfiles", "staticfiles_public", "deploy-package",
    "build", "azure", "*.log", ".pytest_cache", ".vercel",
    # LFS pointers: the Docker build downloads the real files instead.
    "movies.pkl", "similarity.pkl",
)


def stage(dest: Path) -> None:
    shutil.copytree(ROOT / "backend", dest / "backend", ignore=IGNORE)
    shutil.copytree(ROOT / "frontend", dest / "frontend", ignore=IGNORE)
    for name in ("Dockerfile", ".dockerignore", "README.md"):
        shutil.copy2(ROOT / "deploy" / "hf-space" / name, dest / name)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage-only", action="store_true")
    parser.add_argument("--message", default="Deploy from GitHub")
    args = parser.parse_args()

    stage_dir = Path(tempfile.mkdtemp(prefix="phemis-hf-")) / "space"
    stage(stage_dir)
    print(f"Staged at {stage_dir}")
    if args.stage_only:
        return 0

    token = os.environ.get("HF_TOKEN")
    if not token:
        print("ERROR: set HF_TOKEN first.")
        return 1

    from huggingface_hub import HfApi

    api = HfApi(token=token)
    api.create_repo(SPACE_ID, repo_type="space", space_sdk="docker", exist_ok=True)
    api.upload_folder(
        folder_path=str(stage_dir),
        repo_id=SPACE_ID,
        repo_type="space",
        commit_message=args.message,
        delete_patterns="*",  # remove stale files on the Space
    )
    owner, name = SPACE_ID.split("/")
    print(f"Uploaded. Build logs: https://huggingface.co/spaces/{SPACE_ID}")
    print(f"App URL: https://{owner.lower()}-{name.lower()}.hf.space")
    return 0


if __name__ == "__main__":
    sys.exit(main())
