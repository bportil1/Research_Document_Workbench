#!/usr/bin/env python3
"""Vendor the pinned Ace browser distribution for notebook code cells."""
from __future__ import annotations

from pathlib import Path
import shutil
import tempfile
import sys
import zipfile

ACE_VERSION = "1.44.0"
ARCHIVE_URL = f"https://github.com/ajaxorg/ace-builds/archive/refs/tags/v{ACE_VERSION}.zip"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tech_documents.external_access import asset_cli, download_asset, require_asset_download

DESTINATION = ROOT / "tech_documents" / "web" / "static" / "vendor" / "ace"


def main(*, standalone_allow_external: bool = False) -> None:
    require_asset_download(standalone_allow_external=standalone_allow_external)
    with tempfile.TemporaryDirectory(prefix="rdw-ace-") as temp_dir:
        temp = Path(temp_dir)
        archive = temp / "ace-builds.zip"
        print(f"Downloading Ace {ACE_VERSION}...")
        download_asset(ARCHIVE_URL, archive, standalone_allow_external=standalone_allow_external)
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(temp)
        source = temp / f"ace-builds-{ACE_VERSION}" / "src-min-noconflict"
        if not source.exists():
            raise SystemExit("Ace archive did not contain src-min-noconflict.")
        if DESTINATION.exists():
            shutil.rmtree(DESTINATION)
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, DESTINATION)
    print(f"Vendored Ace {ACE_VERSION} into {DESTINATION.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main(standalone_allow_external=asset_cli(__doc__ or "Provision local browser assets."))
    except PermissionError as exc:
        raise SystemExit(str(exc)) from exc
