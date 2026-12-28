from sentence_transformers import SentenceTransformer

modele = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

phrases = [
    "Produit net bancaire (PNB) : revenus tirés de l'activité de la banque",
    "Frais généraux : salaires, locaux et informatique",
    "Coût du risque : provisions pour les prêts que les emprunteurs ne paient plus",
    "Caisse, banques centrales : argent disponible immédiatement",
    "Dettes envers la clientèle : dépôts des clients sur leurs comptes",
]

questions = [
    "Combien la banque a-t-elle perdu sur les crédits non remboursés ?",
    "Quel est le PNB ?",
]
vecteurs = modele.encode(phrases, normalize_embeddings=True)
for question in questions:
    print("\n", question)
    # recopie ici l'encodage de la question, les scores et l'affichage
    vecteur_q = modele.encode(question, normalize_embeddings=True)
    print("Taille d'un vecteur :", len(vecteur_q))

    scores = vecteurs @ vecteur_q          # @ : le produit scalaire
    for score, phrase in sorted(zip(scores, phrases), reverse=True):
        print(f"{score:.2f}  {phrase}")