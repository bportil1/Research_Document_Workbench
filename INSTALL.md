# Research Document Workbench — Installation Guide

**PREPARED & AUTHORED BY BRYAN PORTILLO**

Research Document Workbench · standalone and PAH-managed installation

**Documented release:** 0.6.14 · **Edition:** 4 December 2026

## 1. Installation choices

Research Document Workbench is a standalone application. PAH is optional and does not install or own its document projects.

| Configuration | Installs | Intended use |
| --- | --- | --- |
| **Core Python API** | `research-document-workbench` package | Local project, file, diagram, LaTeX helper and presentation APIs without Flask |
| **Standalone web workbench** | `.[web]` extra | Browser editor, document projects, notebooks and UI workflows |
| **PAH-managed instance** | Installed web workbench plus PAH Core | Independent Workbench process launched and supervised by PAH |
| **Optional exporters** | Local TeX/Quarto/nbconvert and browser assets as needed | PDF, PowerPoint, Beamer, Reveal.js and document exports |

Python **3.10+** is required. Installation of Python wheels and optional system programs may require a configured local package cache or explicit network access. No step below requires cloning embedded PAH submodules.

## 2. Standalone installation

From the root of the **standalone** Research Document Workbench repository:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[web]'
python run.py
```

In a browser on the same machine, open:

```text
http://127.0.0.1:5050
```

`python app.py` remains a compatibility launcher. The default server is for **local use**; do not expose its file, notebook, or compiler operations to untrusted networks. The `run()` function defaults to `debug=True`, so treat the standalone launcher as a local development/user process rather than a hardened network service.

An alternative for source checkouts is `python -m pip install -r requirements.txt`, but the package extra is the recommended packaging-consistent installation. `requirements-core.txt` describes the standard-library-only core dependencies and is not a full web installation.

### Core-only installation

For scripts using the reusable API without the web server:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -c "from tech_documents import DocumentEngine; print('DocumentEngine import: OK')"
```

Notebook operations load their dependencies when needed. Installing the Python core alone does not install Flask, Jupyter, Quarto, or TeX tools.

## 3. Optional local compilation and exports

The application checks local capabilities and makes unsupported exports unavailable with a reason rather than implying every output is always supported.

| Feature | Requirement |
| --- | --- |
| LaTeX/PDF compilation | `latexmk` with compatible TeX tools, or Tectonic as fallback |
| BibTeX/bibliography workflows | Applicable TeX Live packages and `biber` where needed |
| Notebook editing and execution | `nbformat`, `jupyter_client`, `ipykernel` and a usable `python3` kernel (included in `.[web]`) |
| Notebook HTML/Markdown export | `nbconvert` (included in `.[web]`) |
| Offline notebook Reveal.js export | Local Reveal.js assets and `nbconvert` |
| Notebook Word/PowerPoint/PDF/Beamer outputs | Quarto, with TeX for PDF/Beamer |
| Markdown to Beamer/Reveal.js/PowerPoint | Local Quarto, with TeX for Beamer |
| Native `.tex` Beamer project PDF | `latexmk`/TeX toolchain or Tectonic; uses original project assets |
| Imported style previews | Appropriate local renderer/compiler; explicit preview action |

On Ubuntu/Pop!_OS, a typical TeX starting point is:

```bash
sudo apt update
sudo apt install -y latexmk texlive-latex-extra
```

Some research documents also require:

```bash
sudo apt install -y texlive-science texlive-bibtex-extra biber
```

These commands modify system packages and typically access configured package repositories. Install only those packages needed for your papers and presentation formats. `system_requirements.sh` is a convenience script that runs privileged package commands; inspect it before execution.

Quarto is an **optional external executable**, not bundled with the Python package. Confirm tool discovery using:

```bash
command -v latexmk
command -v tectonic
command -v quarto
python -c "import nbformat, jupyter_client, nbconvert; print('Notebook prerequisites: OK')"
```

A missing executable is not necessarily a failed Workbench installation; it limits the corresponding export/compile target.

## 4. Browser assets and connectivity

The live Workbench uses local browser assets only (including Markdown rendering, sanitization, KaTeX, Mermaid, syntax highlighting, jsPDF, Ace and Reveal.js). It does not fall back to CDNs. Missing libraries reduce rich rendering capabilities, but source editing and local file operations remain available.

Managed provisioning through PAH setup uses the current canonical external communication policy. In standalone mode, install PAH_Shared 0.4.1 or a compatible runtime policy contract from a trusted local source, and explicitly consent to the network operation only when appropriate:

```bash
python scripts/vendor_ace.py --allow-external
python scripts/vendor_reveal.py --allow-external
python scripts/vendor_preview.py --allow-external
```

These commands intentionally download pinned browser distributions. They do not override managed policy or hard offline flags. For an offline installation, copy an already provisioned, verified `tech_documents/web/static/vendor/` tree from a trusted local installation instead. The generated vendor directories are ignored by Git; retain their upstream notices. No download is started when opening a document or the Workbench UI.

When permission is denied, Tectonic uses its local cache (`--only-cached`); install required TeX packages beforehand. External images or scripts in the live browser preview are blocked. Notebook execution, TeX/Quarto execution and files opened in an external browser remain trusted-content operations, not an OS network sandbox.

## 5. Storage and project boundaries

In standalone mode, `DocumentEngine()` defaults to the repository root as its **data root**; user projects, build results, style registries and the linked-project catalog are managed by Workbench. Linked external folders are used **in place** and are not copied during attachment.

- `documents/` — Workbench-created projects.
- `builds/` — generated compilation results.
- `.workbench-projects.json` — locally linked project catalog, guarded by a cross-process lock.
- `.workbench-presentation-styles/` — installed versioned styles.
- `.workbench-presentation-configs/` — saved per-presentation export profiles.
- `.workbench-presentation-previews/` — locally rendered style previews.
- Project-local `builds/notebooks/` and `builds/presentations/` — selected export results.

These are runtime/user-data locations, not release documentation directories. Avoid committing personal projects, generated files or machine-local registries. Use a dedicated storage root with `DocumentEngine('/path/to/storage')` where the core API is used programmatically.

## 6. PAH-managed installation and multiple instances

PAH Core and Research Document Workbench must be installed as **independent, standalone repositories**. Do not edit or install from `Project_Assistant_Host/modules/*`.

1. Install the Workbench web package in the Python environment PAH will use for discovered module adapters:

   ```bash
   python -m pip install -e '.[web]'
   ```

2. Confirm adapter discovery in that environment:

   ```bash
   python -c "from tech_documents.pah_integration import WorkbenchRuntimeAdapter; print(WorkbenchRuntimeAdapter().status())"
   ```

3. Install and start PAH Core using `INSTALL.md` in the separate PAH repository. PAH is not a dependency of standalone Workbench.
4. In PAH **Instances**, choose the discovered `tech_documents` module and **New Instance**. PAH supplies a unique ID, runtime directory and loopback port, and can stop that instance independently.
5. If the selected PAH workspace exposes a `documents` resource, the adapter passes it as an **initial linked-folder hint**. Workbench keeps control of project creation, linking, selection and storage.

The PAH entry point `tech_documents.pah_integration:WorkbenchRuntimeAdapter` supplies a `process_launch_spec()` for `python -m tech_documents.process_ui`. Running `process_ui` by itself without the PAH-assigned environment is not the standalone launch procedure.

PAH-managed Workbench instances use a persistent data root under `${XDG_DATA_HOME:-~/.local/share}/research-document-workbench` (or `WORKBENCH_DATA_ROOT`, if configured) and distinct per-instance build directories. User-authored projects and linked-folder registrations remain persistent. Two instances deliberately editing the same source file are **not** guaranteed to resolve simultaneous save conflicts.

## 7. Verify the installation

```bash
python -c "from tech_documents import DocumentEngine; print('Core import OK')"
python -c "from tech_documents.pah_integration import WorkbenchRuntimeAdapter; print('PAH adapter import OK')"
python -m pytest tests/test_document_engine.py tests/test_presentation_service.py tests/test_pah_multi_instance.py -q
```

Tests require `pytest` (`python -m pip install -e '.[dev]'` if it is not already installed). Full presentation and browser tests may require optional tools not installed on the machine.

For the standalone UI, create a small Markdown document, save it, confirm the preview, then check the available output formats in **Presentations → Style & export…**. Missing Quarto or TeX should be reported as unavailable rather than causing unrelated features to fail.

## 8. Troubleshooting

| Symptom | Check |
| --- | --- |
| `ModuleNotFoundError: flask` | Install the `.[web]` extra in the active Python environment. |
| `python run.py` does not open the UI | Check the process output, port `5050`, and loopback URL. |
| LaTeX build blocked | Review preflight diagnostics, main file, TeX packages, figures and bibliography dependencies. |
| Notebook kernel unavailable | Verify `ipykernel`, the local `python3` kernel and notebook dependencies in the active environment. |
| Reveal.js slides unavailable offline | Verify `scripts/vendor_reveal.py` outputs are installed locally. |
| PowerPoint, Beamer or Word export unavailable | Check Quarto; for PDF/Beamer also check a local TeX engine. |
| Rich Markdown/diagram preview unavailable | Verify the local preview vendor tree; there is no CDN fallback. |
| PAH cannot launch a new instance | Confirm installation in PAH's interpreter and discovery of the `pah.runtimes` adapter. |
| A linked folder is missing | Confirm the external path still exists; attaching does not copy it. |

**Security note:** LaTeX compilation and Python notebook execution can run arbitrary local code. Only compile or execute content you trust.

## Documentation and attribution

For complete use instructions, see [USER_MANUAL.md](USER_MANUAL.md). For a short feature summary, see [README.md](README.md).

**Document author: Bryan Portillo.** This guide describes the documented 0.6.14 implementation; optional third-party tooling retains its independent provenance and installation requirements.
