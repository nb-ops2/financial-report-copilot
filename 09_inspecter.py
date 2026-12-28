import json

with open("data/base.json", encoding="utf-8") as f:
    base = json.load(f)

print("Total :", len(base))
print("Tableaux :", sum(b["type"] == "tableau" for b in base))
print("Textes :", sum(b["type"] == "texte" for b in base))

courts = [b for b in base if len(b["texte"]) < 80]
print("Blocs de moins de 80 caractères :", len(courts))
for b in courts[:10]:
    print(b["page"], "|", b["texte"])