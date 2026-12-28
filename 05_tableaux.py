def est_simple(entete):
    return None not in entete[1:]

def ligne_en_phrase(titre, entete, ligne):
    morceaux = [titre, ligne[0] or ""]
    for nom, valeur in zip(entete[1:], ligne[1:]):
        if nom and valeur:                      # ignore les cases vides
            nom = nom.replace("\n", " ")
            morceaux.append(f"{nom} : {valeur}")
    if len(morceaux) == 2:                      # aucune valeur trouvée
        return None
    return " | ".join(morceaux)

# Test avec des chiffres inventés, sans le PDF
entete = ["En millions d'euros", "Exercice\n2025", "Exercice\n2024", "Valeur %"]
ligne = ["PNB", "210,0", "200,0", "5 %"]
print(est_simple(entete))
print(ligne_en_phrase("Compte de résultat", entete, ligne))