#!/usr/bin/env python3
"""Provision pinned local preview libraries; never used during page rendering."""
from pathlib import Path, PurePosixPath
import shutil
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tech_documents.external_access import asset_cli, download_asset, require_asset_download

DESTINATION = ROOT / "tech_documents/web/static/vendor/preview"
# npm package, pinned version, registry tarball basename, local directory,
# required browser entrypoints. Include the complete distribution for fonts/chunks.
PACKAGES = (
    ("marked", "14.1.2", "marked", "marked", ("lib/marked.umd.js",)),
    ("dompurify", "3.1.6", "dompurify", "dompurify", ("dist/purify.min.js",)),
    ("@highlightjs/cdn-assets", "11.10.0", "cdn-assets", "highlight", ("highlight.min.js", "styles/github-dark.min.css")),
    ("katex", "0.16.11", "katex", "katex", ("dist/katex.min.js", "dist/katex.min.css", "dist/contrib/auto-render.min.js")),
    ("mermaid", "11.4.1", "mermaid", "mermaid", ("dist/mermaid.min.js",)),
    ("jspdf", "2.5.1", "jspdf", "jspdf", ("dist/jspdf.umd.min.js",)),
)


def unpack(archive: Path, target: Path) -> None:
    """Copy regular package files only; never execute npm or archive hooks."""
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle:
            parts = PurePosixPath(member.name).parts
            if not parts or parts[0] != "package" or ".." in parts or "\\" in member.name:
                raise ValueError("Unexpected package archive path")
            if not member.isfile():
                if not member.isdir():
                    raise ValueError("Unexpected non-regular package archive entry")
                continue
            path = target.joinpath(*parts[1:])
            path.parent.mkdir(parents=True, exist_ok=True)
            with bundle.extractfile(member) as source, path.open("wb") as output:
                shutil.copyfileobj(source, output)


def main(*, standalone_allow_external: bool = False) -> None:
    require_asset_download(standalone_allow_external=standalone_allow_external)
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rdw-preview-", dir=DESTINATION.parent) as scratch:
        root = Path(scratch)
        staged = root / "preview"
        for package, version, basename, directory, required in PACKAGES:
            archive = root / "package.tgz"
            url = f"https://registry.npmjs.org/{package}/-/{basename}-{version}.tgz"
            download_asset(url, archive, standalone_allow_external=standalone_allow_external)
            target = staged / directory
            unpack(archive, target)
            if not all((target / path).is_file() for path in required):
                raise ValueError(f"Incomplete browser distribution: {package}@{version}")
            archive.unlink()
        # All packages validated before replacing an existing local asset set.
        (staged / "VERSIONS").write_text("\n".join(f"{p}@{v}" for p, v, *_ in PACKAGES) + "\n", encoding="utf-8")
        old = root / "old"
        if DESTINATION.exists():
            DESTINATION.rename(old)
        try:
            staged.rename(DESTINATION)
        except OSError:
            if old.exists():
                old.rename(DESTINATION)
            raise


if __name__ == "__main__":
    try:
        main(standalone_allow_external=asset_cli(__doc__))
    except (PermissionError, ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
