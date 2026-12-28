import re
from rank_bm25 import BM25Okapi

phrases = [
    "Produit net bancaire (PNB) : revenus tirés de l'activité de la banque",
    "Frais généraux : salaires, locaux et informatique",
    "Coût du risque : provisions pour les prêts que les emprunteurs ne paient plus",
    "Caisse, banques centrales : argent disponible immédiatement",
    "Dettes envers la clientèle : dépôts des clients sur leurs comptes",
]       # tes 5 phrases enrichies
questions = [
    "Combien la banque a-t-elle perdu sur les crédits non remboursés ?",
    "Quel est le PNB ?",
]     # tes 2 questions

MOTS_VIDES = {"le", "la", "les", "l", "de", "du", "des", "d", "et", "sur", "que",
              "est", "a", "t", "elle", "pour", "ne", "plus", "leurs", "quel", "combien"}

def decouper(texte):
    return [m for m in re.findall(r"\w+", texte.lower()) if m not in MOTS_VIDES]


bm25 = BM25Okapi([decouper(p) for p in phrases])

for question in questions:
    print("\n", question)
    scores = bm25.get_scores(decouper(question))
    for score, phrase in sorted(zip(scores, phrases), reverse=True):
        print(f"{score:.2f}  {phrase}")