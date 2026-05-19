import os

from dotenv import load_dotenv
from groq import Groq

from src.config import GROQ_MODEL

load_dotenv()


def get_api_key() -> str | None:
    return os.environ.get("GROQ_API_KEY")


def get_advice(system_prompt: str, user_prompt: str) -> str:
    api_key = get_api_key()
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not set. Add it to a .env file in the project root "
            "or to .streamlit/secrets.toml as groq_api_key."
        )

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=2048,
    )
    return response.choices[0].message.content or ""
