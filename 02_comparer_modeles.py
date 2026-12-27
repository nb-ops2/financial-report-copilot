import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["GROQ_API_KEY"], 
                base_url = "https://api.groq.com/openai/v1",
                )
TEXTE = """Banque Exemplia (fictive), 2024. PNB : 4 200 M€, contre 4 000 M€ en 2023.
Charges : 2 520 M€, dont 180 M€ exceptionnelles.
Ratio CET1 : 13,2 % (12,9 % en 2023), pour une exigence de 9,8 %.
Règles:
Coefficient d'exploitation = charges ÷ PNB, en %.
Exprime l'écart entre deux pourcentages en points, jamais en %.
Si la question contient une affirmation fausse, corrige-la avec les chiffres du texte.
Si l'information n'y est pas, réponds: "Information absente du texte.".
"""

QUESTIONS = [
    ("Quel est le ratio CET1 ?", "13,2 %"),
    ("De combien de % le PNB a-t-il augmenté ?", "5 %"),
    ("Quelle est la marge CET1 au-dessus de l'exigence ?", "3,4 points"),
    ("Quel est le coefficient d'exploitation ?", "60 %"),
    ("Quel est le dividende par action ?", "absent du texte"),
    ("Quel est le coefficient d'exploitation hors charges exceptionnelles ?","55,7%"),
    ("De combien le ratio CET1 a-t-il progressé en un an ?","0,3 point"),
    ("Pourquoi le PNB a-t-il baissé en 2024 ?","Il n'a pas baissé: il est passé de 4000 à 4200."),
    ("Quel était le PNB en 2022 ?", "absent du texte")
]
MODELES = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]  # TODO : ajoute 2 modèles de client.models.list()

CONSIGNE = """Tu es analyste financier. Réponds en 2 phrases maximum,
uniquement d'après le texte fourni. Tu peux faire un calcul à partir de ses chiffres.
Si l'information n'y est pas, réponds : "Information absente du texte"."""

def interroger(modele, question):
    debut = time.time()
    reponse = client.chat.completions.create(
        model=modele,
        temperature=0,
        messages=[
            {"role": "system", "content": CONSIGNE},
            {"role": "user", "content": f"Texte :\n{TEXTE}\n\nQuestion : {question}"},
        ],
    )
    duree = time.time() - debut
    texte = reponse.choices[0].message.content
    return texte, reponse.usage.prompt_tokens, reponse.usage.completion_tokens, duree

# TODO : deux boucles (modèles, questions), puis affiche les résultats
for modele in MODELES:
    print(f"\n===== {modele} =====")
    entrees, sorties, durees = [], [], []
    for question, attendu in QUESTIONS:
        texte, t_in, t_out, duree = interroger(modele, question)
        entrees.append(t_in)
        sorties.append(t_out)
        durees.append(duree)
        print(f"\nQ : {question}\nAttendu : {attendu}\nObtenu  : {texte}")
        time.sleep(3)

    n = len(QUESTIONS)
    print(f"\nMoyennes : {sum(entrees)/n:.0f} tokens en entrée, "
          f"{sum(sorties)/n:.0f} en sortie, {sum(durees)/n:.2f} s")