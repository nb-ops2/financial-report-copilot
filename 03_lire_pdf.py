import pymupdf

doc = pymupdf.open("data/rapport.pdf")
print("Nombre de pages :", doc.page_count)

for i in range(doc.page_count):
    texte = doc[i].get_text()              # le texte de la page i
    nb = len(texte)                # son nombre de caractères : pense à len()
    if(nb<200):
        print(f"Page {i + 1} : {nb} caractères")
for i in range(doc.page_count):
    texte = doc[i].get_text().lower()
    if "total actif" in texte or "total de l" in texte:
        print("Bilan possible, page", i + 1)
page = doc[33 - 1]          # ta page du bilan
print(page.get_text(sort=True))

tableaux = page.find_tables()
print("Tableaux trouvés :", len(tableaux.tables))

for tableau in tableaux.tables:
    for ligne in tableau.extract():
        print(ligne)

page = doc[32]
lignes = page.find_tables().tables[0].extract()
entete = lignes[0]

for ligne in lignes[1:]:
    intitule = ligne[0]
    valeur_2025 = ligne[-2]      # avant-dernière colonne
    valeur_2024 = ligne[-1]
    if valeur_2025:              # ignore les titres comme "ACTIF"
        print(f"Bilan consolidé, en millions d'euros | {intitule} | {entete[-2]} : {valeur_2025} | {entete[-1]} : {valeur_2024}")