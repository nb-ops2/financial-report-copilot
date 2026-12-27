import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["GROQ_API_KEY"], 
                base_url = "https://api.groq.com/openai/v1",
                )

reponse = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    temperature=0,
    messages=[
        {"role": "system", "content": "Tu es analyste financier.Je m'appelle Niama. Réponds en 2 phrases."},
        {"role": "user", "content": "Comment je m'appelle ?"},
    ],
)
print(reponse.choices[0].message.content)
print(reponse.usage)