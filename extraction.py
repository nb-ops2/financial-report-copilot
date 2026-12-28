import pymupdf

PAGES_A_PROBLEME = {13, 67}            # find_tables() y plante

def est_simple(entete):
    return None not in entete[1:]

def ligne_en_phrase(titre, entete, ligne):
    morceaux = [titre, ligne[0] or ""]
    for nom, valeur in zip(entete[1:], ligne[1:]):
        if nom and valeur:                      # ignore les cases vides
            nom = nom.replace("\n", " ")
            if nom == "Valeur %":
                nom = "Variation (en millions d'euros, puis en %)"
            morceaux.append(f"{nom} : {valeur}")
    if len(morceaux) == 2:                      # aucune valeur trouvée
        return None
    return " | ".join(morceaux)

def lire_tableaux(doc, numero):
    if numero in PAGES_A_PROBLEME:
        return []
    page = doc[numero-1]
    resultat = page.find_tables()
    blocs = []
    for tableau in resultat.tables:
        lignes = tableau.extract()
        entete = lignes[0]
        titre = f"Page {numero} | {entete[0]}"
        if est_simple(entete):
            section = ""
            for ligne in lignes[1:]:
                phrase = ligne_en_phrase(titre + section, entete, ligne)
                if phrase:
                    blocs.append(phrase)
                elif ligne[0]:
                    section = f" | {ligne[0]}"
        else:
            blocs.append(titre + "\n" + tableau.to_markdown())
    return blocs

if __name__ == "__main__":
    doc = pymupdf.open("data/rapport.pdf")
    for numero in [16, 33, 61, 55]:
        print(f"\n===== Page {numero} =====")
        for bloc in lire_tableaux(doc, numero)[:15]:
            print(bloc)