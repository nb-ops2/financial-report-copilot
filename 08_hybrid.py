from sentence_transformers import SentenceTransformer
import re
from rank_bm25 import BM25Okapi

modele = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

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

vecteurs = modele.encode(phrases, normalize_embeddings=True)
for question in questions:
    print("\n", question)
    # recopie ici l'encodage de la question, les scores et l'affichage
    vecteur_q = modele.encode(question, normalize_embeddings=True)
    print("Taille d'un vecteur :", len(vecteur_q))

    scores = vecteurs @ vecteur_q          # @ : le produit scalaire
    for score, phrase in sorted(zip(scores, phrases), reverse=True):
        print(f"{score:.2f}  {phrase}")

def classer(scores, seuil=None):
    paires = sorted(zip(scores, phrases), reverse=True)
    return [p for s, p in paires if seuil is None or s > seuil]

def fusion(classements, k=60):
    points = {}
    for classement in classements:
        for rang, phrase in enumerate(classement, start=1):
            points[phrase] = points.get(phrase, 0) + 1 / (k + rang)
    return sorted(points, key=points.get, reverse=True)

for question in questions:
    par_sens = classer(vecteurs @ modele.encode(question, normalize_embeddings=True))
    par_mots = classer(bm25.get_scores(decouper(question)), seuil=0)
    print("\n", question)
    for phrase in fusion([par_sens, par_mots])[:3]:
        print("-", phrase)

print(modele.max_seq_length)     # en tokens