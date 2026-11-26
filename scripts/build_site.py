"""Stage the Obsidian vault into build/docs, then run MkDocs on it.

Usage:  python scripts/build_site.py [stage|build|serve]

Staging keeps the vault itself untouched and converts Obsidian-only syntax:
  - [[Note]] / [[Note|alias]]  -> Markdown links (plain text if the note doesn't exist yet)
  - ![[drawing.excalidraw]]    -> the SVG the Excalidraw plugin auto-exported (drawing.excalidraw.svg)
  - ![[image.png]]             -> Markdown images (resolved by file name, like Obsidian)
Skipped: .obsidian, templates, scripts, *.excalidraw.md, and empty notes.
"""
import os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "docs"
SKIP_DIRS = {".obsidian", ".git", ".trash", ".venv", "build", "site", "templates", "scripts", "__pycache__"}
SKIP_FILES = {"README.md", "requirements.txt", "mkdocs.yml", "Makefile", ".gitignore", "netlify.toml"}

WIKI = re.compile(r"(!?)\[\[([^\]|#]+)(#[^\]|]*)?(?:\|([^\]]+))?\]\]")
# Obsidian renders a list right after a text line; Python-Markdown needs a blank line first.
LIST_AFTER_TEXT = re.compile(r"^((?![-*+] |\d+\. |\s|>|\||#|```|---).+)\n(?=[-*+] |\d+\. )", re.M)
# Obsidian shows an embed on its own line as a block; Markdown would put it inline after the text above.
EMBED_AFTER_TEXT = re.compile(r"^([^\n>].*)\n(?=!\[\[[^\n]*\]\][ \t]*$)", re.M)


def aliases(text):
    """Frontmatter `aliases: [a, b]`, so [[old name]] links keep working after a rename."""
    m = re.search(r"\A---\n.*?^aliases:\s*\[([^\]]*)\]", text, re.M | re.S)
    return [a.strip().strip("\"'") for a in m.group(1).split(",") if a.strip()] if m else []


def vault_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            p = Path(dirpath) / f
            rel = p.relative_to(ROOT)
            if rel.as_posix() in SKIP_FILES or f.endswith(".excalidraw.md") or f.endswith(".excalidraw"):
                continue
            if f.endswith(".md") and p.stat().st_size == 0:
                continue
            yield rel


def convert(text, notes, assets):
    text = LIST_AFTER_TEXT.sub(r"\1\n\n", text)
    text = EMBED_AFTER_TEXT.sub(r"\1\n\n", text)

    def link(m):
        bang, target, anchor, alias = m.group(1), m.group(2).strip(), m.group(3) or "", m.group(4)
        if bang:
            # ![[drawing.excalidraw]] -> drawing.excalidraw.svg, which the Excalidraw plugin
            # auto-exports next to the drawing on save
            name = re.sub(r"\.excalidraw(\.md)?$", ".excalidraw.svg", target.split("/")[-1])
            path = assets.get(name.lower())
            if not path:
                print(f"warning: embed not found: {target}", file=sys.stderr)
                return ""
            alt = "" if alias is None or alias.replace("%", "").isdigit() else alias
            return f"![{alt}]({quote(path)})"
        label = alias or target
        dest = notes.get(target.lower())
        return f"[{label}]({quote(dest)}{anchor})" if dest else label

    return WIKI.sub(link, text)


def stage():
    if OUT.exists():
        shutil.rmtree(OUT)
    files = list(vault_files())
    notes, assets = {}, {}
    for rel in files:
        if rel.suffix == ".md":
            notes[rel.with_suffix("").as_posix().lower()] = rel.as_posix()
            notes[rel.stem.lower()] = rel.as_posix()
            for alias in aliases((ROOT / rel).read_text(encoding="utf-8")):
                notes.setdefault(alias.lower(), rel.as_posix())
        else:
            assets[rel.name.lower()] = rel.as_posix()
    for rel in files:
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel.suffix == ".md":
            dst.write_text(convert((ROOT / rel).read_text(encoding="utf-8"), notes, assets), encoding="utf-8")
        else:
            shutil.copy2(ROOT / rel, dst)
    if not (OUT / "index.md").exists():
        pages = sorted(r for r in files if r.suffix == ".md")
        lines = ["# Knowledge Base", ""] + [f"- [{r.stem}]({quote(r.as_posix())})" for r in pages]
        (OUT / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"staged {len(files)} files into {OUT.relative_to(ROOT)}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    stage()
    if cmd == "build":
        subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict", "-f", str(ROOT / "mkdocs.yml")], check=True)
    elif cmd == "serve":
        subprocess.run([sys.executable, "-m", "mkdocs", "serve", "-f", str(ROOT / "mkdocs.yml")], check=True)
    elif cmd != "stage":
        sys.exit(f"unknown command: {cmd}")


if __name__ == "__main__":
    main()
