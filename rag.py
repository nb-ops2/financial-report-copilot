import os
import time
from dotenv import load_dotenv
from openai import OpenAI
from recherche import chercher

load_dotenv()
client = OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url="https://api.groq.com/openai/v1")

CONSIGNE = """Tu es analyste financier. Réponds en 2 phrases maximum,
uniquement d'après les extraits fournis.

Règles :
- Cite la page de chaque chiffre, par exemple (p. 33).
- Donne l'unité et l'année.
- Coefficient d'exploitation = frais généraux ÷ produit net bancaire, en %.
- Pour un chiffre, utilise d'abord les extraits de type "tableau". Dans un extrait
  de type "texte", un chiffre peut être séparé de son intitulé.
- N'utilise les comptes NON consolidés que si la question les demande.
- Si l'information n'y est pas, réponds : "Information absente des extraits".
- Réponds seulement à la question posée, sans commentaire sur ce qui manque.
- Si la question contient une affirmation fausse, corrige-la avec les extraits."""

def etiquette(b):
    infos = f"page {b['page']}, {b['type']}"
    if b["page"] in {108, 109}:
        infos += ", comptes NON consolidés"
    return f"[{infos}]"

def repondre(question):
    blocs = chercher(question)
    extraits = "\n\n".join(f"{etiquette(b)} {b['texte'][:1500]}" for b in blocs)
    reponse = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        messages=[
            {"role": "system", "content": CONSIGNE},
            {"role": "user", "content": f"Extraits :\n{extraits}\n\nQuestion : {question}"},
        ],
    )
    return reponse.choices[0].message.content

if __name__ == "__main__":
    for question in ["Quel est le total de l'actif en 2025 ?",
                     "Quel est le produit net bancaire en 2025 ?",
                     "Combien valent les frais généraux en 2024 ?",
                     "Quel est le nom du chien du directeur ?"]:
        print("\n###", question)
        print(repondre(question))
        time.sleep(20)               # respecte le quota gratuit