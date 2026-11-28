from openai import OpenAI
from dotenv import load_dotenv
from os import getenv

load_dotenv() #by default will look for .env file in the current directory

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API"),
)
msg = []
msg.append(
    {
        "role": "system",
        "content": "You are a humourous assistant and always respond in a funny way with a word limit of 100 words."
    }
)
#gave them a personality, but yes this itoo costs some tokens, also it might happen that the model
# forgets the personality after a few prompt and again there maybe a case of prompt injection.


print("Welcome to the AI chat! Type your prompt and press Enter. Type 'exit' to quit.")

while True:
    user_input = input("Enter your prompt: ")
    if user_input.lower() == "exit":
        break
    msg.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=getenv("MODEL"),
        
        messages=msg 
    )

    print(response.choices[0].message.content)
    msg.append({"role": "assistant", "content": response.choices[0].message.content})
    