# Knowledge Base

My notes, kept as an [Obsidian](https://obsidian.md) vault and versioned with git.

## Layout

| Path | What |
|---|---|
| `*.md` (root) | Notes |
| `templates/note.md` | Shared template for new notes (Templater: *Create new note from template*) |
| `assets/excalidraw/` | Diagrams: `*.excalidraw.md` is the editable drawing, `*.excalidraw.svg` is its export |
| `scripts/build_site.py`, `mkdocs.yml`, `Makefile` | Static site build |

## Diagrams (Excalidraw)

Diagrams are made with the **Obsidian Excalidraw plugin** that ships in this vault
(`.obsidian/plugins/obsidian-excalidraw-plugin`).

1. Command palette: *Excalidraw: Create new drawing*. New drawings go to `assets/excalidraw/`;
   name them `<note-slug>-<what>`.
2. The plugin is set to **auto-export SVG on save**, so `<note-slug>-<what>.excalidraw.svg` is written next to the drawing.
3. Embed that SVG with a standard Markdown image, on its own line:
   `![What it shows](assets/excalidraw/<note-slug>-<what>.excalidraw.svg)`.
   The plugin's *insert drawing* command produces this form too (embed type: SVG, Markdown links).

Standard Markdown images render everywhere: Obsidian, GitHub and the static site.
Avoid `![[...]]` embeds and `> [!callout]` blocks in notes: they are Obsidian-only and show as raw text on GitHub.
To change a diagram, open the `.excalidraw.md` file, edit, save; the SVG updates.

Commit both the `.excalidraw.md` (editable source) and the `.excalidraw.svg` (export).

## Static site

Built with [MkDocs](https://www.mkdocs.org) and the [Material theme](https://squidfunk.github.io/mkdocs-material/). The vault is copied into `build/docs` first, turning `[[wikilinks]]` into
normal links; the notes themselves are never changed. Output goes to `site/`.

```sh
make setup   # once: creates .venv and installs requirements.txt
make serve   # MkDocs dev server, live reload, http://127.0.0.1:8000
make build   # plain HTML/CSS/JS in ./site; any static host can serve it
```

No `make` on Windows? Run the same steps directly:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\build_site.py serve
```
