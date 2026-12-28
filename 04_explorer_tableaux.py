import sys
import pymupdf

numero = int(sys.argv[1])          # le numéro donné dans le terminal
doc = pymupdf.open("data/rapport.pdf")
page = doc[numero - 1]
resultat = page.find_tables()

for tableau in resultat.tables:
    print(f"Page {numero} : {tableau.extract()[0]}")