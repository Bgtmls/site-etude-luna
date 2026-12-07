#!/usr/bin/env python3
"""Test sur les notes d'exemple (tests/exemple), site EN CLAIR. Usage : check_exemple.py <site construit> <manifeste>"""
import json, sys
from pathlib import Path

site, manifest = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
everything = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in site.rglob("*") if p.suffix in {".html", ".json", ".xml"})
errors = []
def must(cond, msg):
    if not cond: errors.append(msg)
must(manifest["imported_method_notes"] == ["Méthode/Marque exemple.md", "Méthode/Outil exemple.md"],
     f"outils importés inattendus : {manifest['imported_method_notes']}")
must(manifest["method_list_missing"] == ["Outil absent", "Outil privé"], f"outils manquants : {manifest['method_list_missing']}")
must(manifest["chapters_done"] == [1] and manifest["chapters_total"] == 8, "le chapitre 1 sur 8 doit être compté")
must(manifest["cards"] == 3, f"3 cartes attendues, {manifest['cards']} trouvées")
must(manifest["vocabulary"] == 1, "1 notion attendue")
for secret in ["Contenu du grimoire non importé", "Texte privé du grimoire", "Phrase secrète lunaire", "SR:!2026", "Modèle à ne pas publier"]:
    must(secret not in everything, f"texte non autorisé publié : {secret}")
must(not any("photo" in p.name for p in site.rglob("*")), "image publiée")
must((site / "glossaire.html").is_file(), "page Glossaire absente")
must((site / "revision.html").is_file(), "page Révision absente")
must('<script src="./static/revision.js" defer></script></head>' in (site / "revision.html").read_text(encoding="utf-8"), "quiz non branché")
must("progress-bar" in (site / "index.html").read_text(encoding="utf-8"), "barre de progression absente")
outil = next(site.rglob("outil-exemple.html"), None)
must(outil is not None and "Outil de méthode" in outil.read_text(encoding="utf-8"), "badge « Outil de méthode » absent")
must("Cartes des outils de méthode" in (site / "revision.html").read_text(encoding="utf-8"), "section méthode absente de la Révision")
if errors:
    print("❌ " + "\n❌ ".join(errors)); sys.exit(1)
print("✅ Test des notes d'exemple réussi (pont de méthode, exclusions, chapitres, cartes).")
