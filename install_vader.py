#!/usr/bin/env python3
"""Install the NLTK VADER lexicon with robust fallback behavior.

Primary path:
- Use ``nltk.download('vader_lexicon')`` into the selected NLTK data directory.

Fallback path:
- Download the official NLTK package zip directly and place it at:
  <download_dir>/sentiment/vader_lexicon.zip

The script exits with status code 0 on success and 1 on failure.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

# Official NLTK-hosted package for vader lexicon
NLTK_VADER_ZIP_URL = (
    "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/"
    "sentiment/vader_lexicon.zip"
)

# Keep a compatibility default matching the original script's intent/behavior.
LEGACY_DEFAULT_DIR = Path(
    r"C:\Users\rockw\AppData\Local\Python\pythoncore-3.14-64\Lib\nltk\data"
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install NLTK VADER lexicon")
    parser.add_argument(
        "--download-dir",
        type=Path,
        default=None,
        help=(
            "NLTK data directory to install into. "
            "Default: $NLTK_DATA_DIR, otherwise legacy path from original script."
        ),
    )
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout in seconds")
    return parser.parse_args(argv)


def resolve_download_dir(explicit_dir: Path | None) -> Path:
    if explicit_dir is not None:
        return explicit_dir
    env_dir = os.environ.get("NLTK_DATA_DIR")
    if env_dir:
        return Path(env_dir)
    return LEGACY_DEFAULT_DIR


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _nltk_download(download_dir: Path) -> bool:
    import nltk  # imported lazily to keep failure localized

    ensure_dir(download_dir)
    print(f"Installing via nltk downloader to: {download_dir}")
    ok = nltk.download("vader_lexicon", download_dir=str(download_dir), quiet=True)
    if not ok:
        return False

    # Verify that nltk can resolve the resource from this directory.
    if str(download_dir) not in nltk.data.path:
        nltk.data.path.insert(0, str(download_dir))

    nltk.data.find("sentiment/vader_lexicon.zip")
    return True


def _download_to_file(url: str, destination: Path, timeout: int = 30) -> None:
    ensure_dir(destination.parent)
    with urllib.request.urlopen(url, timeout=timeout) as response:
        with tempfile.NamedTemporaryFile(delete=False, dir=str(destination.parent)) as tmp:
            shutil.copyfileobj(response, tmp)
            temp_name = tmp.name

    Path(temp_name).replace(destination)


def _manual_fallback(download_dir: Path, timeout: int = 30) -> Path:
    target_zip = download_dir / "sentiment" / "vader_lexicon.zip"
    print(f"Using fallback direct download to: {target_zip}")
    _download_to_file(NLTK_VADER_ZIP_URL, target_zip, timeout=timeout)
    return target_zip


def install_vader(download_dir: Path, timeout: int = 30) -> bool:
    try:
        if _nltk_download(download_dir):
            print("✅ VADER lexicon installed successfully via nltk.download")
            return True
    except Exception as err:
        print(f"⚠️  nltk downloader failed: {err}")

    try:
        path = _manual_fallback(download_dir, timeout=timeout)
        print(f"✅ VADER lexicon fallback download complete: {path}")
        return True
    except Exception as err:
        print(f"❌ Fallback installation failed: {err}")
        return False


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    download_dir = resolve_download_dir(args.download_dir)
    print(f"Selected download directory: {download_dir}")
    ok = install_vader(download_dir=download_dir, timeout=args.timeout)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
