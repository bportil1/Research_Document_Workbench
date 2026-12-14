# Research Document Workbench

**Local document, notebook, diagram, and presentation authoring for research projects**

**PREPARED & AUTHORED BY BRYAN PORTILLO**

Research Document Workbench software development and documentation

**Release documented:** 0.6.14 · **Documentation edition:** 4 December 2026

Research Document Workbench provides a browser-based workspace for writing, editing, building, presenting, and exporting research documents. It works independently and exposes a reusable Python `DocumentEngine` for applications that need document functionality. [Project Assistant Host (PAH)](#working-with-pah) can launch independent Workbench processes without taking over project management.

## At a glance

| Work area | What you can do |
| --- | --- |
| **Projects and files** | Create local projects, attach existing directories, manage nested files, and keep a separate Documents Root and LaTeX main file. |
| **Research writing** | Edit Markdown, LaTeX, BibTeX, text, and `.diagram` sources; use split/preview modes and detached editor or preview windows. |
| **LaTeX and PDF** | Create article, IEEE, report, or minimal starters; preflight references and dependencies; compile with `latexmk` or fall back to Tectonic. |
| **Jupyter notebooks** | Edit and execute `.ipynb` cells through a local Python kernel; retain outputs and create presentation slides from notebook content. |
| **Presentations** | Work with notebook, Markdown, and native Beamer presentations; use the unified **Style & export…** workflow. |
| **Presentation styles** | Inspect and import versioned Beamer themes, Reveal.js CSS, and PowerPoint reference styles; organize pinned style families, preview styles, and transfer portable bundles. |
| **Diagram Builder** | Edit structured `.diagram` sources, render grouped Mermaid graphs, export SVG/PNG/PDF, and insert figures into writing projects. |

**Scope:** Export availability depends on installed local tools. A style that can be imported is not necessarily a style that can be rendered in every output format; Workbench reports its available targets and missing prerequisites.

## Quick start

Python 3.10 or newer is required. From this standalone repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[web]'
python run.py
```

Open `http://127.0.0.1:5050` in a local browser. The legacy `python app.py` launcher remains available. The web extra includes notebook-related Python dependencies; PDF compilation, presentation conversions, and optional local browser assets require additional tools. See [INSTALL.md](INSTALL.md) for reproducible installation, offline considerations, and dependency checks.

## First research-writing session

1. Select **New project** or **Attach folder** to work in an existing local project.
2. Open a source file from **Files**, or create one using **+F** or **+N** for a Python notebook.
3. For LaTeX, inspect **Directory context**, choose the main `.tex`, and use **Compile** to review preflight findings and the resulting PDF.
4. For a talk, select **Presentations**, choose a Markdown/notebook/native Beamer source, then use **Style & export…** for compatible outputs.
5. Save and keep the original source alongside generated assets. Workbench does not require converting author-owned Markdown, LaTeX, or BibTeX into a proprietary file format.

See [USER_MANUAL.md](USER_MANUAL.md) for complete workflows, presentation-style management, and troubleshooting.

## Working with PAH

Standalone Workbench owns its project catalog, linked folders, documents, style registry, notebooks, and builds. When integrated with PAH, the host provides an **Instances** launcher, process supervision, a local port, runtime identity, and an optional starting document-directory hint. Workbench continues to own the projects and their contents.

| Capability | Standalone | Via PAH |
| --- | --- | --- |
| Project creation, editing, builds and styles | Workbench | Workbench |
| Document/LaTeX/notebook/presentation operations | Workbench | Workbench |
| Independent module-process launch and stop | Run/stop directly | PAH Instances, when adapter is available |
| Shared host workspace context | Not required | Optional starting documents resource |
| Cross-module navigation and handoffs | Independent/manual | Only where the installed PAH integration supports it |

The installed `pah.runtimes` entry point advertises `tech_documents` through `WorkbenchRuntimeAdapter`. Its `process_launch_spec()` describes a separate loopback-only UI process; it does not give PAH control over the Workbench project catalog.

## Reusable document engine

The Python core can be imported without Flask:

```python
from tech_documents import DocumentEngine

engine = DocumentEngine('/path/to/workbench-storage')
engine.create_project('paper')
engine.save_file('paper', 'notes.md', '# Research notes\n')
print(engine.list_projects())
```

The core has no mandatory web-framework or notebook dependency at import time. Notebook execution requires the relevant optional packages and a usable local Jupyter kernel.

## Privacy and safe use

Workbench is designed for local use and normally binds the standalone web UI to `127.0.0.1`. Notebook code and LaTeX compilation can execute local code; use trusted projects and review untrusted source before running or compiling it. The live Workbench loads browser preview libraries only from local assets and restricts automatic browser subresource requests to its own origin. Asset provisioning requires the PAH_Shared runtime policy contract (0.4.1 or compatible), current managed permission or explicit standalone consent. Missing assets degrade rich previews rather than falling back to CDNs. Tectonic uses cached packages when external downloads are not permitted. This is managed-operation enforcement, not a sandbox for trusted notebook cells, TeX/Quarto projects, other local executables, or exported documents opened outside the Workbench.

## Documentation and attribution

- [User Manual](USER_MANUAL.md) — everyday editing, notebooks, diagrams, presentations and style workflows.
- [Installation Guide](INSTALL.md) — standalone setup, optional exporters, local assets and PAH integration.

**Document author: Bryan Portillo.** Research Document Workbench development and the documentation for this release are credited to Bryan Portillo. Existing document formats, scientific typesetting systems, renderers and imported style assets are identified as their own antecedents or dependencies; this statement does not claim authorship of those tools.
