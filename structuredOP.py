# This file shows formatted output but with ollama native way to call, "ai.py" is written in 
# open_AI compatible way.

from openai import OpenAI
from ollama import chat
from dotenv import load_dotenv
from os import getenv
from pydantic import BaseModel
load_dotenv()

client = OpenAI(
    base_url = getenv("BASE_URL"),
    api_key = getenv("API"),
)

class Country(BaseModel):
    name : str
    capital : str
    languages: list[str]

response = chat(
    model = getenv("MODEL"),
    messages = [{
        "role": "user",
        "content": "Tell me about canada"
    }],
    format= Country.model_json_schema(),
)
print("HI")
country = Country.model_validate_json(response.message.content)
print(country)
print()