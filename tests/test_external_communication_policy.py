"""Offline tests for the owner-managed external communication boundaries."""
from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
from unittest import mock
import urllib.request

import pytest

from tech_documents import compilation, external_access
from scripts import vendor_ace, vendor_preview, vendor_reveal

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def clean_policy(monkeypatch):
    for key in ("PAH_EXTERNAL_POLICY_FILE", "PAH_EXTERNAL_POLICY_REVISION", "PAH_EXTERNAL_POLICY_ALLOW",
                "PAH_HOST_INSTANCE_ID", "PAH_MODULE_INSTANCE_ID", "PAH_LOCAL_ONLY", "PIP_NO_INDEX", "GIT_ALLOW_PROTOCOL"):
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def bound_policy(tmp_path, monkeypatch, clean_policy):
    pytest.importorskip("pah_shared.runtime_policy")
    policy_dir = tmp_path / ".pah"
    policy_dir.mkdir()
    path = policy_dir / "external_communication.json"
    revision = "a" * 32
    def write(allowed, rev=revision):
        path.write_text(json.dumps({"schema": "pah-external-policy@1", "allow_external": allowed, "revision": rev}))
    write(True)
    monkeypatch.setenv("PAH_EXTERNAL_POLICY_FILE", str(path))
    monkeypatch.setenv("PAH_EXTERNAL_POLICY_REVISION", revision)
    monkeypatch.setenv("PAH_EXTERNAL_POLICY_ALLOW", "1")
    return write


@pytest.mark.parametrize("module", [vendor_ace, vendor_reveal, vendor_preview])
def test_asset_script_denial_before_side_effects(module, tmp_path, monkeypatch, clean_policy):
    target = tmp_path / "absent" / "vendor"
    monkeypatch.setattr(module, "DESTINATION", target)
    monkeypatch.setattr(module, "download_asset", lambda *a, **k: pytest.fail("download attempted"))
    with pytest.raises(PermissionError):
        module.main()
    assert not target.parent.exists()


def test_live_revocation_and_managed_consent_override(bound_policy, tmp_path, monkeypatch):
    calls = []
    class Opener:
        def open(self, url, **kwargs):
            calls.append(url)
            return io.BytesIO(b"asset")
    monkeypatch.setattr(urllib.request, "build_opener", lambda *a: Opener())
    external_access.download_asset("https://example.invalid/a", tmp_path / "a")
    assert (tmp_path / "a").read_bytes() == b"asset"
    bound_policy(False, "b" * 32)
    with pytest.raises(PermissionError):
        external_access.download_asset("https://example.invalid/b", tmp_path / "b", standalone_allow_external=True)
    assert calls == ["https://example.invalid/a"]
    assert not (tmp_path / "b").exists()


def test_redirect_rechecks_policy(bound_policy, tmp_path, monkeypatch):
    def fake_build(handler):
        class Opener:
            def open(self, url, **kwargs):
                bound_policy(False, "b" * 32)
                handler.redirect_request(urllib.request.Request(url), None, 302, "", {}, "https://example.invalid/redirect")
                pytest.fail("redirect allowed after revocation")
        return Opener()
    monkeypatch.setattr(urllib.request, "build_opener", fake_build)
    with pytest.raises(PermissionError):
        external_access.download_asset("https://example.invalid/start", tmp_path / "asset")
    assert not (tmp_path / "asset").exists()


def test_standalone_download_requires_consent(clean_policy, monkeypatch):
    pytest.importorskip("pah_shared.runtime_policy")
    assert not external_access.external_permission("browser_asset_download")["permitted"]
    assert external_access.external_permission("browser_asset_download", standalone_allow_external=True)["permitted"]
    monkeypatch.setenv("PIP_NO_INDEX", "1")
    assert not external_access.external_permission("browser_asset_download", standalone_allow_external=True)["permitted"]


def test_missing_shared_contract_fails_closed(monkeypatch):
    with mock.patch.dict("sys.modules", {"pah_shared.runtime_policy": None}):
        assert not external_access.external_permission("browser_asset_download", standalone_allow_external=True)["permitted"]


def test_tectonic_live_policy_and_explicit_cache_only(bound_policy, tmp_path, monkeypatch):
    calls = []
    def fake(cmd, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(compilation.subprocess, "run", fake)
    compilation.compile_with_tectonic(tmp_path / "paper.tex", tmp_path)
    compilation.compile_with_tectonic(tmp_path / "paper.tex", tmp_path, no_network=True)
    bound_policy(False, "b" * 32)
    compilation.compile_with_tectonic(tmp_path / "paper.tex", tmp_path)
    assert ["--only-cached" in cmd for cmd in calls] == [False, True, True]


def test_preview_archive_rejects_nonregular_or_traversal(tmp_path):
    archive = tmp_path / "bad.tgz"
    with tarfile.open(archive, "w:gz") as bundle:
        info = tarfile.TarInfo("package/../escape")
        info.size = 1
        bundle.addfile(info, io.BytesIO(b"x"))
    with pytest.raises(ValueError):
        vendor_preview.unpack(archive, tmp_path / "target")
    assert not (tmp_path / "escape").exists()


def test_preview_provisioning_uses_local_fixture_archives(bound_policy, tmp_path, monkeypatch):
    destination = tmp_path / "vendor" / "preview"
    monkeypatch.setattr(vendor_preview, "DESTINATION", destination)
    calls = []
    def fake_download(url, archive, **kwargs):
        package = vendor_preview.PACKAGES[len(calls)]
        calls.append(url)
        with tarfile.open(archive, "w:gz") as bundle:
            for name in package[-1]:
                info = tarfile.TarInfo("package/" + name)
                info.size = 1
                bundle.addfile(info, io.BytesIO(b"x"))
    monkeypatch.setattr(vendor_preview, "download_asset", fake_download)
    vendor_preview.main()
    assert len(calls) == len(vendor_preview.PACKAGES)
    for _, _, _, folder, paths in vendor_preview.PACKAGES:
        assert all((destination / folder / path).is_file() for path in paths)
    assert (destination / "VERSIONS").is_file()


def test_template_all_preview_assets_are_local():
    template = (ROOT / "tech_documents/web/templates/index.html").read_text()
    assert not re.search(r'(?:src|href)="(?:https?:)?//', template)
    expected = {f"/static/vendor/preview/{directory}/{path}" for _, _, _, directory, paths in vendor_preview.PACKAGES for path in paths}
    assert all(path in template for path in expected)
    assert template.index("/static/preview_compat.js") < template.index("/static/app.js")


@pytest.mark.skipif(shutil.which("node") is None, reason="Node unavailable")
def test_missing_js_libraries_safe_fallback():
    path = ROOT / "tech_documents/web/static/preview_compat.js"
    js = r'''
const fs = require('fs'); const vm = require('vm'); const assert = require('assert');
const notice = {hidden: true}; const context = {document: {getElementById: () => notice}};
context.window = context;
vm.createContext(context); vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const hostile = '<img src="https://example.invalid/x" onerror="alert(1)">';
const rendered = context.DOMPurify.sanitize(context.marked.parse(hostile));
assert(!rendered.includes('<img')); assert(rendered.includes('&lt;img')); assert(!notice.hidden);
context.marked.setOptions({}); context.mermaid.initialize({});
'''
    subprocess.run(["node", "-e", js, str(path)], check=True, capture_output=True)


def test_live_html_policy_header_and_local_api(tmp_path, monkeypatch):
    pytest.importorskip("flask")
    from tech_documents.web import app as web
    from tech_documents import DocumentEngine
    monkeypatch.setattr(web, "engine", DocumentEngine(tmp_path))
    client = web.app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    policy = response.headers["Content-Security-Policy"]
    assert "connect-src 'self'" in policy and "img-src 'self' data: blob:" in policy
    assert "https:" not in policy and "cdn.jsdelivr.net" not in response.get_data(as_text=True)
    assert client.get("/api/projects").status_code == 200
