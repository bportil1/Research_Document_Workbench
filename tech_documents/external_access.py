"""Owner-side use of the shared PAH runtime contract (no policy writes)."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import urllib.request


def external_permission(operation: str, *, standalone_allow_external: bool = False) -> dict:
    try:
        from pah_shared.runtime_policy import external_decision, RUNTIME_POLICY_CONTRACT_VERSION
        if RUNTIME_POLICY_CONTRACT_VERSION != 1:
            raise ImportError("unsupported runtime policy contract")
    except ImportError:
        return {"permitted": False, "blockers": [
            "External operations require PAH_Shared runtime policy contract 1 (0.4.1 or compatible)."
        ]}
    return external_decision(operation, standalone_allow_external=standalone_allow_external)


def require_asset_download(*, standalone_allow_external: bool = False) -> None:
    decision = external_permission("browser_asset_download", standalone_allow_external=standalone_allow_external)
    if not decision["permitted"]:
        raise PermissionError(" ".join(decision["blockers"]))


def download_asset(url: str, destination: Path, *, standalone_allow_external: bool = False) -> None:
    """Check immediately before an HTTPS request, including every redirect."""
    from urllib.parse import urlsplit

    def check(target: str) -> None:
        if urlsplit(target).scheme != "https":
            raise PermissionError("Browser asset acquisition requires HTTPS.")
        require_asset_download(standalone_allow_external=standalone_allow_external)

    class GuardedRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            check(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = urllib.request.build_opener(GuardedRedirect())
    check(url)
    with opener.open(url, timeout=60) as response, destination.open("wb") as stream:
        shutil.copyfileobj(response, stream)


def asset_cli(description: str) -> bool:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--allow-external", action="store_true",
                        help="Explicit standalone consent for this download; cannot override a managed or offline policy.")
    return parser.parse_args().allow_external
