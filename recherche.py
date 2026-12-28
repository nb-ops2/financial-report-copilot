import json
import os
import re
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from itertools import zip_longest

MOTS_VIDES = {"le", "la", "les", "l", "de", "du", "des", "d", "et", "sur", "que",
              "est", "a", "t", "elle", "pour", "ne", "plus", "leurs", "quel", "combien", "en"}                      # recopie ta liste

def decouper(texte):
    return [m for m in re.findall(r"\w+", texte.lower()) if m not in MOTS_VIDES]

def pour_vecteur(texte):
    return re.sub(r"^Page \d+ \| (En millions d.euros \| )?", "", texte)

with open("data/base.json", encoding="utf-8") as f:
    base = [b for b in json.load(f) if b["type"] == "tableau" or len(b["texte"]) >= 80]
textes = [b["texte"] for b in base]

modele = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
FICHIER = "data/vecteurs.npy"
if os.path.exists(FICHIER):
    vecteurs = np.load(FICHIER)         # déjà calculés
else:
    vecteurs = modele.encode([pour_vecteur(t) for t in textes], normalize_embeddings=True, show_progress_bar=True)
    np.save(FICHIER, vecteurs)

bm25 = BM25Okapi([decouper(t) for t in textes])


def chercher(question, n=10):
    sens = vecteurs @ modele.encode(question, normalize_embeddings=True)
    mots = bm25.get_scores(decouper(question))
    par_sens = np.argsort(-sens)[:50]                       # numéros des 50 meilleurs blocs
    par_mots = [i for i in np.argsort(-mots)[:50] if mots[i] > 0]
    choisis = []
    for a, b in zip_longest(par_mots, par_sens):
        for i in (a, b):
            if i is not None and i not in choisis:
                choisis.append(i)
    return [base[i] for i in choisis[:n]]

def diagnostiquer(question, page, mot):
    sens = vecteurs @ modele.encode(question, normalize_embeddings=True)
    mots = bm25.get_scores(decouper(question))
    for i, b in enumerate(base):
        if b["page"] == page and b["type"] == "tableau" and mot in b["texte"]:
            rang_sens = list(np.argsort(-sens)).index(i) + 1
            rang_mots = list(np.argsort(-mots)).index(i) + 1
            print(f"{mot} (p.{page}) : sens {rang_sens}e, mots {rang_mots}e")


if __name__ == "__main__":
    for question in ["Quel est le total de l'actif en 2025 ?",
                     "Quel est le produit net bancaire en 2025 ?",
                     "Combien valent les frais généraux en 2024 ?"]:
        print("\n###", question)
        for bloc in chercher(question):
            print(f"[p.{bloc['page']}] {bloc['texte'][:150]}")
    diagnostiquer("Quel est le total de l'actif en 2025 ?", 33, "TOTAL ACTIF")
    diagnostiquer("Quel est le produit net bancaire en 2025 ?", 16, "Produit net bancaire")
    diagnostiquer("Combien valent les frais généraux en 2024 ?", 16, "Frais généraux")