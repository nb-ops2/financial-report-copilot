import json
import unicodedata
import pymupdf
from extraction import lire_tableaux

def nettoyer(texte):
    texte = unicodedata.normalize("NFKC", texte)   # répare les "fi" collés
    return " ".join(texte.split())                 # retire les espaces en trop

def decouper_texte(texte, taille=400, recouvrement=80):
    morceaux = []
    debut = 0
    while debut < len(texte):
        morceaux.append(texte[debut : debut + taille])
        debut += taille - recouvrement                               # avancer, mais garder 80 caractères
    return morceaux

doc = pymupdf.open("data/rapport.pdf")
base = []
for numero in range(1, doc.page_count + 1):
    for bloc in lire_tableaux(doc, numero):
        base.append({"page": numero, "type": "tableau", "texte": bloc})
    texte = nettoyer(doc[numero-1].get_text())
    for morceau in decouper_texte(texte):
        base.append({"page": numero, "type": "texte", "texte": morceau})

with open("data/base.json", "w", encoding="utf-8") as f:
    json.dump(base, f, ensure_ascii=False, indent=2)

print("Nombre de blocs :", len(base))