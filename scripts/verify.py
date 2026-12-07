#!/usr/bin/env python3
"""Garde-fou : vérifie le site construit AVANT sa publication.

Usage : python3 scripts/verify.py <dossier du site construit> <manifeste.json écrit par prepare.py>

Le script s'arrête en erreur (et la publication est bloquée) si :
  - une image, un fichier .base ou une note exclue se retrouve dans le site ;
  - un commentaire <!--SR:...--> ou un passage privé retiré (« Mes résultats ») apparaît ;
  - un lien interne mène à une page qui n'existe pas (lien cassé) ;
  - un lien [[...]] n'a pas été converti.
Bibliothèque standard de Python uniquement.
"""

from __future__ import annotations

import html
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".avif", ".heic", ".bmp", ".tif", ".tiff", ".pdf"}
TEXT_EXT = {".html", ".json", ".xml", ".txt", ".md"}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def slug_variants(stem: str) -> set[str]:
    base = fold(stem)
    return {base.replace(" ", "-"), re.sub(r"[^a-z0-9]+", "-", base).strip("-")}


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []
        self.text: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


def target_exists(root: Path, page: Path, href: str) -> bool:
    parts = urlsplit(href)
    path = unquote(parts.path)
    if not path:
        return True  # simple ancre (#titre) sur la même page
    base = page.parent
    target = (base / path).resolve() if not path.startswith("/") else None
    if target is None:
        return True  # chemins absolus : non utilisés par Quartz (liens relatifs)
    candidates = [target, target.with_name(target.name + ".html"), target / "index.html"]
    return any(c.is_file() for c in candidates if str(c).startswith(str(root)))


def main(site: Path, manifest_path: Path) -> int:
    root = site.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    problems: list[str] = []
    files = [p for p in root.rglob("*") if p.is_file()]
    rel_paths = [p.relative_to(root).as_posix() for p in files]

    # 1. Fichiers interdits : images du coffre, .base, dossiers exclus
    for rel in rel_paths:
        low = fold(rel)
        ext = Path(rel).suffix.lower()
        if ext == ".base" or ".obsidian" in low:
            problems.append(f"Fichier interdit publié : {rel}")
        if ext in IMAGE_EXT and not (rel.startswith("static/") or rel.endswith("-og-image.webp") or rel.endswith("og-image.webp")):
            problems.append(f"Image publiée (non autorisée) : {rel}")
        for bad in ("modeles/", "bases/", "pieces-jointes/", "pieces jointes/"):
            if bad in low.replace("è", "e"):
                problems.append(f"Dossier exclu publié : {rel}")
    # (les .base sont déjà contrôlés par leur extension ; leur nom, ex. « Glossaire », est aussi une page générée)
    watched = manifest["excluded_notes"] + [f for f in manifest["ignored_files"] if not f.lower().endswith(".base")]
    for item in watched:
        for variant in slug_variants(Path(item).stem):
            for rel in rel_paths:
                if variant and variant in fold(rel):
                    problems.append(f"Contenu exclu « {item} » retrouvé dans : {rel}")

    # 2. Textes interdits + liens cassés
    secrets = []
    for snippet in manifest["removed_private_snippets"]:
        for piece in snippet.split("|"):
            clean = fold(re.sub(r"[*_>#→`]", " ", piece))
            if len(clean) >= 12:  # assez long pour éviter les faux positifs (« Question »)
                secrets.append(clean)
    broken = 0
    pages = 0
    for path in files:
        if path.suffix.lower() not in TEXT_EXT:
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        if "<!--SR:" in raw or "<!-- SR:" in raw:
            problems.append(f"Commentaire <!--SR:...--> publié dans : {rel}")
        if path.suffix.lower() == ".html":
            pages += 1
            parser = LinkCollector()
            parser.feed(raw)
            text = fold(html.unescape(" ".join(parser.text)))
            if "[[" in text:
                problems.append(f"Lien [[...]] non converti dans : {rel}")
            for href in parser.links:
                if re.match(r"^[a-z][a-z0-9+.-]*:", href) or href.startswith("//"):
                    continue  # lien externe (https:, mailto:…)
                if not target_exists(root, path, href):
                    broken += 1
                    problems.append(f"Lien cassé dans {rel} → {href}")
        else:
            text = fold(html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        for secret in secrets:
            if secret in text:
                problems.append(f"Passage privé retrouvé dans {rel} : « {secret[:60]} »")

    print(f"Vérifié : {len(files)} fichiers, {pages} pages HTML, {len(secrets)} passages privés surveillés.")
    if problems:
        print(f"\n❌ {len(problems)} problème(s) — publication bloquée :")
        for p in sorted(set(problems)):
            print("  - " + p)
        return 1
    print("✅ Aucun fichier exclu, aucun passage privé, aucun lien cassé.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
