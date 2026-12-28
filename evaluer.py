import csv
import json
import time
from recherche import chercher
from rag import repondre

with open("questions.json", encoding="utf-8") as f:
    questions = json.load(f)

lignes = []
for q in questions:
    pages = [b["page"] for b in chercher(q["question"])]
    blocs = chercher(q["question"])
    trouvee = "-" if q["preuve"] is None else any(q["preuve"] in b["texte"] for b in blocs)
    reponse = repondre(q["question"])
    lignes.append([q["type"], q["question"], q["attendu"], reponse, q["page"], trouvee, ""])
    print(q["question"], "| page trouvée :", trouvee)
    time.sleep(20)

with open("resultats.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["type", "question", "attendu", "obtenu", "page", "page_trouvee", "note"])
    w.writerows(lignes)