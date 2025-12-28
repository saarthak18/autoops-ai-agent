import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"   # or llama3

def ask_llm(system_prompt: str, user_prompt: str):
    prompt = f"""
SYSTEM:
{system_prompt}

USER:
{user_prompt}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=60
    )

    response.raise_for_status()
    return response.json()["response"]
