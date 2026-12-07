#!/usr/bin/env python3
"""Test du site PROTÉGÉ sur les notes d'exemple. Usage : check_protege.py <site construit> <manifeste>"""
import json, sys
from pathlib import Path

site, manifest = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
everything = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in site.rglob("*") if p.suffix in {".html", ".json", ".xml", ".js"})
errors = []
def must(cond, msg):
    if not cond: errors.append(msg)
must(manifest["protected"], "le contenu doit être préparé avec un mot de passe")
index = (site / "index.html").read_text(encoding="utf-8")
revision = (site / "revision.html").read_text(encoding="utf-8")
must("data-encrypted=" in index, "accueil non chiffré")
must("data-encrypted=" in revision, "page Révision non chiffrée")
must("progress-bar" not in index, "barre de progression lisible sans mot de passe")
must("flashcard-front" not in everything, "cartes lisibles sans mot de passe")
must('<script src="./static/revision.js" defer></script></head>' in revision, "script du quiz absent de l'en-tête de Révision")
must("Saisis le mot de passe" in everything and "This page is encrypted" not in everything, "écran de mot de passe non traduit")
must("Page protégée" in index, "titre d'onglet non masqué")
scripts = "".join(f.read_text(encoding="utf-8", errors="replace") for f in site.rglob("*.js"))
must('"encrypted-pages:decryptedShadowEntries:site-etude-luna"' in scripts
     and '"encrypted-pages:decryptedShadowEntries"' not in scripts,
     "mémoire du module de mot de passe partagée avec les autres sites (risque d'erreurs 404)")
if errors:
    print("❌ " + "\n❌ ".join(errors)); sys.exit(1)
print("✅ Test du site protégé réussi (tout chiffré, quiz branché, écran en français).")
