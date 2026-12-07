#!/usr/bin/env python3
"""Garde-fou du site PROTÉGÉ : vérifie que tout est chiffré AVANT publication.

Usage : LUNA_PASSWORD=... python3 scripts/verify_chiffrement.py <site construit> <manifeste.json>

Bloque la publication (code de sortie 1) si :
  - le mot de passe apparaît dans un fichier du site ;
  - une page de contenu n'est pas chiffrée ;
  - un extrait de note (titre, phrase, carte) est lisible en clair, où que ce soit ;
  - l'adresse d'une page chiffrée est listée dans un autre fichier (index de recherche, autre page…).
Complète scripts/verify.py (fichiers exclus, images, passages privés). Bibliothèque standard uniquement.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ENCRYPTED_ATTR = re.compile(r'data-encrypted="[^"]*"')
REDIRECT = re.compile(r'<meta[^>]+http-equiv="refresh"', re.I)
# Libellés du site lui-même (liens du bas de page dans quartz.config.yaml), pas du contenu de notes
SITE_LABELS = {"tableau de bord"}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("’", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


def visible(raw: str) -> str:
    """Texte lisible sans mot de passe : tout, sauf la donnée chiffrée elle-même."""
    return fold(html.unescape(ENCRYPTED_ATTR.sub("", raw)))


def main(site: Path, manifest_path: Path) -> int:
    password = os.environ.get("LUNA_PASSWORD", "")
    if not password:
        print("ERREUR : LUNA_PASSWORD manquant pour la vérification.")
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not manifest.get("protected"):
        print("ERREUR : le contenu a été préparé SANS mot de passe.")
        return 1
    root = site.resolve()
    files = [p for p in root.rglob("*") if p.is_file()]
    problems: list[str] = []
    pw = password.encode("utf-8")

    encrypted, plain, redirects = [], [], []
    for p in files:
        if pw in p.read_bytes():
            problems.append(f"MOT DE PASSE présent dans : {p.relative_to(root).as_posix()}")
        if p.suffix.lower() == ".html":
            raw = p.read_text(encoding="utf-8", errors="replace")
            if REDIRECT.search(raw):
                redirects.append(p)
            elif "data-encrypted=" in raw:
                encrypted.append(p)
            else:
                plain.append(p)

    # 1. Chaque page écrite par prepare.py doit être chiffrée
    if len(encrypted) < manifest["pages_written"]:
        problems.append(f"Seulement {len(encrypted)} pages chiffrées pour {manifest['pages_written']} attendues.")
    for p in plain:
        rel = p.relative_to(root).as_posix()
        if not (rel == "404.html" or rel.endswith("/index.html") or rel.startswith("tags/")):
            problems.append(f"Page NON chiffrée : {rel}")

    # 2. Aucun extrait de note lisible en clair
    fragments = sorted({fold(f) for f in manifest["watched_fragments"] + manifest["removed_private_snippets"]
                        if len(fold(f)) >= 12 and " " in fold(f) and fold(f) not in SITE_LABELS})
    texts = {p: visible(p.read_text(encoding="utf-8", errors="replace"))
             for p in files if p.suffix.lower() in {".html", ".json", ".xml", ".js", ".css", ".txt"} and p not in redirects}
    for p, t in texts.items():
        for f in fragments:
            if f in t:
                problems.append(f"Texte en clair dans {p.relative_to(root).as_posix()} : « {f[:60]} »")

    # 3. Les adresses des pages chiffrées ne sont listées nulle part ailleurs
    stems = {p: fold(p.stem) for p in encrypted if len(p.stem) >= 15}
    for p, t in texts.items():
        for page, stem in stems.items():
            if page != p and stem in t:
                problems.append(f"Adresse de « {page.relative_to(root).as_posix()} » visible dans {p.relative_to(root).as_posix()}")

    print(f"Vérifié : {len(files)} fichiers, {len(encrypted)} pages chiffrées, {len(plain)} pages publiques "
          f"(404, dossiers, étiquettes), {len(redirects)} redirections, {len(fragments)} extraits surveillés.")
    if problems:
        uniq = sorted(set(problems))
        print(f"\n❌ {len(uniq)} problème(s) — publication bloquée :")
        for line in uniq[:80]:
            print("  - " + line)
        return 1
    print("✅ Tout est chiffré : aucun texte en clair, aucun mot de passe, aucune adresse listée.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
