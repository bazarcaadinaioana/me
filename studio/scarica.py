#!/usr/bin/env python3
"""Scarica le clip da un link (Google Drive file o cartella, Dropbox, WeTransfer o link diretto).

Uso:
    python3 studio/scarica.py "<link>" ginger/clip/<nome-pagina>/
Il link di Google Drive deve essere condiviso come "Chiunque abbia il link".
"""
import subprocess
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    link, dest = sys.argv[1], Path(sys.argv[2])
    dest.mkdir(parents=True, exist_ok=True)
    if "drive.google.com" in link or "docs.google.com" in link:
        try:
            import gdown  # noqa: F401
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gdown"], check=True)
        if "/folders/" in link:
            cmd = [sys.executable, "-m", "gdown", "--folder", link, "-O", str(dest)]
        else:
            cmd = [sys.executable, "-m", "gdown", "--fuzzy", link, "-O", str(dest) + "/"]
    elif "wetransfer.com" in link or "we.tl" in link:
        raise SystemExit("WeTransfer: apri il link e copia quello di download diretto, oppure usa Google Drive.")
    else:
        if "dropbox.com" in link:
            link = link.replace("dl=0", "dl=1") if "dl=0" in link else link + ("&" if "?" in link else "?") + "dl=1"
        nome = link.split("?")[0].rstrip("/").split("/")[-1] or "clip.mp4"
        cmd = ["curl", "-L", "--fail", "-o", str(dest / nome), link]
    subprocess.run(cmd, check=True)
    for f in sorted(dest.rglob("*")):
        if f.is_file():
            print(f"{f}  ({f.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
