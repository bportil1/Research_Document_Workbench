# Research Document Workbench — User Manual

**A guided reference for document, notebook, diagram, and presentation workflows**

**PREPARED & AUTHORED BY**

**BRYAN PORTILLO**

Research Document Workbench software development and documentation

**Documented release:** 0.6.14 · **Edition:** 4 December 2026
**Audience:** Researchers, technical writers, collaborators and software users

## Attribution and reading guide

Research Document Workbench is a local application and reusable Python engine documented here by Bryan Portillo. It supports established formats and tools—including Markdown, LaTeX, BibTeX, Jupyter notebooks, Mermaid, Reveal.js, Quarto and Microsoft PowerPoint—without claiming those technologies as original inventions. Imported third-party presentation themes remain attributable to their respective creators.

**How to read this guide:** Start with projects and editing; continue to the LaTeX, notebook, presentation or diagram sections for your work. An output being listed does **not** mean it is available without its renderer/compiler dependencies. For setup instructions, see [INSTALL.md](INSTALL.md).

## 1. Start here

1. Start the installed browser application using `python run.py` from the standalone repository.
2. Open `http://127.0.0.1:5050` on the same machine.
3. Choose **New project** or **Attach folder**. Select the project in the top bar.
4. Use **Files** to open or create source files. The main view exposes **Documents** and **Presentations** purposes.
5. Save your work with **Save** or `Ctrl+S` / `Cmd+S`. Use the preview or export actions appropriate to the source.

The toolbar includes **Compile**, **Preview**, and a **More** menu for additional actions. The file tree and document outline remain accessible in the sidebar. Long manuscripts can be edited without losing the toolbar and filename context.

### Project types and editable sources

| Source | Editor or workflow | Primary result |
| --- | --- | --- |
| `.md`, `.markdown` | Markdown editor and rendered preview | Portable Markdown; compatible exports |
| `.tex` | LaTeX editor, structural checks and compilation | Source plus compiled PDF |
| `.bib` | Raw BibTeX text editor | Bibliography source |
| `.ipynb` | Structured Jupyter notebook editor | Notebook cells, saved outputs and presentation/export options |
| `.diagram` | Plain-text graph source and Diagram Builder | Mermaid preview, SVG/PNG/PDF figure assets |
| `.txt` | Text editor | Original plain text |
| Figures and other assets | Files sidebar | Linked project resources, moves and downloads |

Other assets can be part of the project tree even when not directly editable as text. Workbench does not require proprietary conversion of normal manuscript sources.

## 2. Projects, linked folders and directory context

### Create or attach a project

Use **New project** for a Workbench-managed project. Use **Attach folder** to link an existing local research project, including a Git checkout or Overleaf-exported paper folder. Attached paths are not copied; the underlying directory remains the authoritative location of its files.

The project list and linked registrations are managed by Workbench, not PAH. A project can contain nested paper folders, figures, sources, notebooks and presentation assets.

### Understand the four directory fields

| Field | Meaning |
| --- | --- |
| **Project Root** | Top-level local directory for the selected Workbench project. |
| **Documents Root** | Subdirectory in which the current LaTeX document/build is centered. |
| **Main** | Configured principal `.tex` source. |
| **Build from** | Effective compilation directory used for the selected LaTeX project. |

Use **Directory context** to inspect or change the Documents Root and main `.tex` source. A project such as `HSQA_DBN/` can use `HSQA_DBN/overleaf/` as its Documents Root without moving the repository. Changes to that configuration should be deliberate: the source path, bibliography references and compilation dependencies must remain resolvable.

### File operations

Use **+F** for a new text file, **+N** for a notebook, **+D** for a directory and **↑** to upload a file into the selected folder. Expand nested folders, select an active destination, and use context-menu **Rename**, **Move** and **Delete** actions. You can also drag a file or folder to another folder; recursive deletion requires confirmation. **Download project** creates a portable project archive.

**Preservation note:** Moving or deleting a linked project's file changes the original local file. Attaching a folder is not a backup. Keep copies of valuable documents before restructuring them.

## 3. The text editor and preview

The editor preserves raw Markdown, LaTeX, BibTeX and diagram sources. It supports formatting controls, an outline, split/editor/preview modes, and local undo/redo history. Preferences for layout, sidebar visibility, formatting controls and live preview can be retained in browser storage.

Useful commands:

| Command | Action |
| --- | --- |
| `Ctrl+S` / `Cmd+S` | Save active document |
| `Ctrl+Z` / `Cmd+Z` | Undo |
| `Ctrl+Shift+Z` / `Cmd+Shift+Z` | Redo |
| `Ctrl+Y` | Alternate redo |
| **Top / Line… / Bottom** | Navigate a long source file |
| **Prev error / Next error** | Jump between compiler diagnostics when available |
| **Open Editor Window** | Detach the text editor into another browser window |
| **Open Preview Window** | Detach the preview; preserve PDF page/zoom position when available |

Markdown preview supports headings, tables, lists, fenced code, formulas, and Mermaid diagrams. Browser-rendering libraries are served locally. Install the local browser assets using the installation guide; when absent, rich previews degrade without contacting CDNs.

## 4. LaTeX papers and PDF compilation

### Create a manuscript

Select **New LaTeX document…** and choose a supported starter such as Standard Article, IEEE Conference, IEEE Journal, Report or Minimal. The starter may create a main `.tex`, bibliography file and images folder. Existing LaTeX repositories can instead be attached in place.

A simple example remains ordinary source:

```latex
\documentclass{article}
\begin{document}
\section{Introduction}
Research notes.
\end{document}
```

### Compile and inspect findings

1. Set the Documents Root and main `.tex` using **Directory context**.
2. Choose **Compile**. Workbench checks common class/package availability, `\input`/`\include` paths, figures, bibliography entries, duplicate BibTeX keys, citation keys and basic labels/references.
3. Inspect blocking findings before compiling. **Build anyway** is available where you intentionally want to continue despite reported preflight issues.
4. Review the compiled PDF in the preview pane. Use diagnostic file/line jump actions; **Show raw log** retains access to the complete compiler output.
5. Where appropriate, enable **Live Preview**. It initiates compilation after an editing pause; use it only when the source and toolchain are trusted.

Workbench uses `latexmk` when present, and can fall back to Tectonic. Actual class/package support depends on the local TeX environment. An absent compiler or TeX package is a prerequisite failure rather than evidence the document source is necessarily invalid.

**Security boundary:** TeX compilation processes local source and can invoke installed tools or execute macros. Treat untrusted LaTeX themes or projects as executable content until reviewed.

## 5. Python notebooks

`.ipynb` files are structured Workbench projects rather than raw notebook JSON displayed in a text editor. Create a notebook with **+N**, or open/upload an existing one.

The notebook view supports Markdown, Python and raw cells; adding, deleting, duplicating, reordering, and changing cell types; formatted Markdown and image attachments; and rendering of stored text, HTML, JSON, SVG, PNG/JPEG, tracebacks and stream outputs.

### Run notebook cells

- Use **Ctrl+Enter** to run the selected cell or **Shift+Enter** to run and advance.
- Use **Run All** for all cells, and **Restart & Run All** when a clean kernel state is needed.
- Use **Interrupt**, **Restart Kernel** and **Clear Outputs** for execution/session management.
- Saved notebook/cell metadata, attachments and existing outputs are preserved through the structured editor.

The Python kernel is local and starts only when execution is requested. The Workbench prefers its launching environment, and the kernel operates in the project context. Running a notebook may read/write local files or execute arbitrary code; review notebooks from other sources before running them.

### Notebook document export

Open **Export…** to see the installed capabilities. Notebook exports can include HTML and Markdown through nbconvert, offline Reveal.js slides when local assets are available, and Word/PDF/PowerPoint/Beamer via Quarto plus applicable TeX tools. Export consumes **saved outputs**, not a fresh code execution. To include current calculations, run and save cells before exporting.

## 6. Presentations: overview and source choices

Choose **Presentations** in the main purpose bar. The toolbar provides **Present**, **Find Beamer mains**, **Backup**, and **Style & export…**, with **Build Beamer PDF** for native entrypoints when applicable.

| Source | Primary authoring route | Presentation/export possibilities |
| --- | --- | --- |
| Notebook `.ipynb` | Markdown/code cells and slideshow roles | Live Reveal.js presentation; conversion to `.slides.md`; supported rendered and document formats |
| Markdown `.md` or `.slides.md` | Plain-text slide authoring | Conversion to notebook; rendered Beamer/Reveal.js/PowerPoint with local Quarto prerequisites |
| Native Beamer `.tex` | Complete existing LaTeX slide project | Compile original project directly to PDF, preserving its own preamble, theme and assets |

Presentation support is **source-aware**. A native Beamer project is not silently converted to a notebook or given an unrelated installed style. A notebook's saved build profile is distinct from its source, and rendered presentations are not the same as source-format conversions.

### Live notebook slides

Notebook Markdown cells are slides by default. Presentation-role controls can set subslide, fragment, skip and speaker notes using standard Jupyter slideshow metadata. Code cells generally remain attached to the current slide. **Present** opens a live presentation that uses the same running Python kernel as the authoring view; running code there executes locally.

### Backup conversion between notebook and Markdown

**Backup** can create an alternate `.ipynb` or `.slides.md` source beside the current file. This is a source conversion, not a promise of perfect reproduction of executable notebook behavior in Markdown or vice versa. Review converted content and slideshow roles after creation. Converted sources are independent editable documents.

### Native Beamer workflow

For an existing Beamer project, set its Documents Root, then use **Find Beamer mains** to discover complete main `.tex` entrypoints. Select the main source and **Build Beamer PDF**. Workbench compiles the original project with its theme and local assets; it does not use a Quarto conversion or impose an imported style over the source.

## 7. Unified Style & export workflow

For a supported presentation source, open **Style & export…**. Workbench enumerates supported output formats and supplies a reason for unavailable options.

Three operations must be kept distinct:

1. **Render:** Produce Beamer PDF, Reveal.js HTML or PowerPoint PPTX from a compatible source and optional installed style.
2. **Convert source:** Create notebook `.ipynb` or presentation Markdown `.slides.md` without asserting identical execution semantics.
3. **Export notebook as document:** Produce HTML, Markdown, Word or PDF when corresponding tools are present.

Markdown rendering through Quarto uses an explicit non-execution path, so converting a presentation is not an implicit notebook-run operation. Notebook exporters also reuse stored outputs. Results typically appear inside project-owned `builds/notebooks/` or `builds/presentations/` folders.

### Per-presentation build profiles

You may save an explicit renderer, format, output name and installed style selection as a versioned profile for a particular source. The profile pins the style's manifest fingerprint; changes or missing style versions are reported instead of silently replacing the selection. Saving a profile does not modify the notebook/Markdown/LaTeX source. Clearing a profile does not uninstall a style.

## 8. Presentation styles, previews and families

Workbench has a local, versioned style registry. The registry is separate from manuscript source and independent of PAH Core.

### Import a style

The **Style & export…** tools support inspecting and importing:

- **Beamer:** theme/project ZIPs or supported directories; inspect candidates and select the appropriate theme variant.
- **Reveal.js:** local CSS or ZIP resources.
- **PowerPoint:** `.pptx` reference assets or ZIP resources.

You may provide a permitted upload or choose a path inside an attached Workbench project. Imported styles carry an identifier, version and kind. Inspecting is not compiling, and choosing a style does not automatically trigger its build preview.

### Preview and reuse

For installed styles, request an explicit preview build when available. Previews are cached and can show pages or the output PDF. Native Beamer previews can execute LaTeX macros; inspect imported themes before generating previews. Unsupported preview or rendering tools should produce an availability explanation.

Use **style families** to group pinned Beamer, Reveal.js and PowerPoint styles under one versioned identity for related outputs. Family membership does not imply that each renderer is installed or can produce an output without its own prerequisites.

**Portable style bundles** can export or import style assets and an optional family. The import path validates archive structure, manifest fingerprints and referenced assets before publishing registry entries. A bundle is a local portability mechanism, not a substitute for auditing untrusted theme content.

### Branding and style behavior

Registered styles can provide compatible presentation colors, fonts and assets for their renderer. Rendering is capability-gated: native Beamer mains always retain their own theme, while imported registered styles apply only to supported conversions. Do not describe a CSS theme as a universal replacement for a PowerPoint template.

## 9. Diagram Builder and reusable figures

`.diagram` is an editable text representation of a graph. A node label can be reused across edges, with optional types such as `interface`, `service`, `database`, `hardware` and `custom`.

Example:

```text
@direction TB
@preset research

group Analysis Pipeline
  Input [database] -> Model [service]
  Model -> Report [interface]
end
```

Open a `.diagram` file and choose **Diagram Builder** to see source alongside a live styled preview. The builder supports top-to-bottom, left-to-right, bottom-to-top and right-to-left layouts; Architecture, Research, Pipeline and Minimal presets; group blocks; node/edge counts; and line-specific syntax messages. Use **Apply to file** to save the selected layout/preset into the plain-text source as ordinary directives.

### Export and insert figures

Choose a project-relative output stem such as `figures/pipeline`, then save an SVG, PNG or PDF asset. The builder saves the current diagram source before generating output. You can also **Export + Insert** into a selected project document:

- Markdown: normal relative SVG/PNG image reference.
- LaTeX: PDF/PNG figure with optional caption/label and single/double-column placement.

Output directories are created within the selected project, not a shared repository documentation tree. The Workbench checks for common errors such as missing `graphicx` in the target LaTeX file and avoids duplicate asset references by default.

### Diagram-format limits

The `group ... end` format does not support nested groups, and a node belongs to at most one visual group. Where the same logical component appears in two presentation views, use distinct visual labels or place the shared node outside the groups. The text source remains editable and can be inspected without the builder.

## 10. Persistence, independent instances and PAH integration

Workbench's persistent project catalog records linked folders under its own data root. Catalog modifications use file locking and atomic replacement to avoid lost updates from separate Workbench processes. PAH-managed instances receive separate process IDs, ports and build directories while sharing the module's persistent registration area unless otherwise configured.

**What PAH adds:** a central place to discover, launch, monitor and stop independent Workbench processes, with a selected PAH documents resource offered as an optional initial hint. **What PAH does not take over:** Workbench's own project creation, paper management, notebook kernels, theme registry, source files or compiler results.

Two sessions opened on different paper folders are independently addressable. Two sessions intentionally writing to the *same file* still need user coordination; Workbench does not promise transactional conflict resolution for concurrent editing of one document.

See [INSTALL.md](INSTALL.md) for the `pah.runtimes` adapter and PAH-managed storage configuration.

## 11. Troubleshooting and safe operation

| Symptom | Suggested check |
| --- | --- |
| Blank or missing Markdown/diagram preview | Check the installed local preview assets; there is no CDN fallback. |
| Notebook run fails | Verify Jupyter dependencies, available `python3` kernel, and local file permissions. |
| Missing converted presentation format | Check the availability reason in **Style & export…**, then local Quarto or TeX tools. |
| Native Beamer main not listed | Confirm the Documents Root and whether the `.tex` file is a complete Beamer entrypoint. |
| A style import is rejected | Check type (`.zip`, CSS or PPTX), manifest integrity, filenames and supported theme structure. |
| A style preview is unavailable | Check its renderer/compiler and deliberately request preview generation. |
| An attached project disappears | Confirm the original external path still exists. |
| Paper compilation has many citation warnings | Resolve the earliest blocking bibliography/package error; use the raw log if needed. |
| Another window overwrote a file | Coordinate updates to shared documents; separate instances do not guarantee simultaneous-save conflict detection. |

**Research-safe practice:** Retain source documents, original dataset/experiment evidence, notebook execution records, theme ZIP provenance, and project revisions when the work may need to be reproduced. The Workbench keeps editable source files; integrity checking of an export is not proof of authorship or scientific validity.

## 12. Terminology and attribution

| Term | Meaning |
| --- | --- |
| **Project Root** | Full directory of the selected research or paper project. |
| **Documents Root** | Active subdirectory used for the LaTeX document context. |
| **Build profile** | Saved source-specific renderer/format/style configuration. |
| **Style registry** | Local collection of versioned Beamer, Reveal and PowerPoint style assets. |
| **Style family** | Pinned, versioned group of corresponding renderer-specific styles. |
| **Native Beamer** | Original complete `.tex` slide project, compiled without format conversion. |
| **PAH module instance** | Independently launched Workbench process supervised by the PAH host. |

**Document author: Bryan Portillo.** Research Document Workbench software development and this manual are credited to Bryan Portillo. LaTeX/TeX, BibTeX, Jupyter, Mermaid, Reveal.js, Quarto, PowerPoint formats, and third-party theme assets are established external technologies or inputs, not claimed as original Workbench inventions.
