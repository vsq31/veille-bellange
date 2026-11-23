# -*- coding: utf-8 -*-
"""Génère la page tableau de bord (dashboard/index.html + dashboard/artifact.html)
à partir de la mémoire du dépôt : data/registre.csv et data/journal.csv.

« Nouveau » = lignes dont la « Date vue » est celle du dernier passage du journal
(ou la date passée en argument : python3 scripts/build_dashboard.py 2026-11-23).
"""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(ROOT, "data", "registre.csv"), encoding="utf-8", newline="") as f:
    reg = list(csv.DictReader(f))
with open(os.path.join(ROOT, "data", "journal.csv"), encoding="utf-8", newline="") as f:
    jr = list(csv.DictReader(f))

date_nouveau = sys.argv[1] if len(sys.argv) > 1 else (jr[-1]["Date du passage"] if jr else "")

rows = []
for r in reg:
    rows.append({"id": r["ID"], "vu": r["Date vue"], "cat": r["Catégorie"], "titre": r["Titre"],
                 "det": r["Détails"], "src": r["Source"], "typ": r["Type source"], "pays": r["Pays"],
                 "date": r["Date vente / publication"], "est": r["Estimation"], "prix": r["Prix"],
                 "statut": r["Statut"], "url": r["URL"], "nouveau": r["Date vue"] == date_nouveau})

JOURNAL = [{"date": j["Date du passage"], "type": j["Type"], "ajout": j["Entrées ajoutées"],
            "brief": j["Brief"], "note": j["Remarques"]} for j in jr]

ALERTES = [
    ("Interencheres", "Alerte mot-clé « Bellangé »", "indispensable"),
    ("Drouot.com", "Alerte « Bellangé »", "indispensable"),
    ("eBay.fr", "Recherche sauvegardée « Bellangé » + alerte", "indispensable"),
    ("Leboncoin", "Alerte « bellangé »", "utile"),
    ("Catawiki", "Alerte « Bellangé »", "utile"),
    ("Delcampe", "Alerte « Bellangé »", "utile"),
    ("Invaluable", "Alerte mot-clé « Bellangé »", "utile"),
    ("Proantic", "Alerte « Bellangé »", "utile"),
    ("Google Alerts", "« Hippolyte Bellangé » (hebdo)", "utile"),
    ("Google Scholar", "Alerte « Hippolyte Bellangé »", "utile"),
    ("Gazette Drouot", "Newsletter", "optionnel"),
    ("MutualArt", "Suivre l'artiste (gratuit)", "optionnel"),
]

html = open(os.path.join(ROOT, "dashboard", "template.html"), encoding="utf-8").read()
html = (html.replace("__DATA__", json.dumps(rows, ensure_ascii=False))
            .replace("__JOURNAL__", json.dumps(JOURNAL, ensure_ascii=False))
            .replace("__ALERTES__", json.dumps(ALERTES, ensure_ascii=False)))
head, rest = html.split("<style>", 1)
style, body = rest.split("</style>", 1)
page = ("<!doctype html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        + head + "<style>" + style + "</style>\n</head>\n<body>\n" + body + "\n</body>\n</html>\n")
with open(os.path.join(ROOT, "dashboard", "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
with open(os.path.join(ROOT, "dashboard", "artifact.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("ok", len(rows), "lignes,", sum(r["nouveau"] for r in rows), "nouvelles,", len(JOURNAL), "passages")
