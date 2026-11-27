from openai import OpenAI
from dotenv import load_dotenv
from os import getenv

load_dotenv() #by default will look for .env file in the current directory

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API"),
)
msg = []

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
    