from openai import OpenAI
import numpy as np
import os
from os import getenv
from dotenv import load_dotenv

from tools import TOOLS

load_dotenv()

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API")
)

documents=[]
def load_documents(folder_path):
    for name in sorted(os.listdir(folder_path)):
        if not name.endswith(".txt"):
            continue
        path = os.path.join(folder_path,name)
        with open (path, "r", encoding = "utf-8") as f:
            content = f.read()
            documents.append({
                "source": name, 
                "content": content})
    return documents

#loaded the entire document set 

def addEmbeddings(documents, embedding_model):
    for doc in documents:
        response = client.embeddings.create(
            model=embedding_model,
            input=doc["content"]
        )
        doc["embedding"] = response.data[0].embedding

load_documents(getenv("KNOWLEDGE_FOLDER"))

embedding_model = getenv("TEXT_EMBEDDING_MODEL")
addEmbeddings(documents, embedding_model)

result=[]
def getRelevantDocuments(query, documents, embedding_model, top_k=3):
    response = client.embeddings.create(
        model = embedding_model,
        input = query
    )
    embeddingQ= response.data[0].embedding
    
    for doc in documents:
        score = np.dot(embeddingQ, doc["embedding"]) / (
    np.linalg.norm(embeddingQ) * np.linalg.norm(doc["embedding"])
)
        result.append({
            "score": float(score),
            "source":doc["source"],
            "text":doc["content"],
            "size":len(doc["content"])
        })

    result.sort(key=lambda rec:rec["score"], reverse = True)

getRelevantDocuments("How many leaves do I have in a year", documents, embedding_model, top_k=3)
client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API"),
)    

response = client.chat.completions.create(
    model = getenv("MODEL"),
    # tools = TOOLS,
    messages = [
        {
            "role": "user",
            "content": "I want to know about leaves in a year"
        },
        {
            "role": "assistant",
            "content": "Sure! I can help you with that. Let me fetch the relevant information for you."
        },
        {
            "role": "user",
            "content": "How many leaves do I have in a year"
        }, 
        {
            "role": "assistant",
            "content": result[:3][0]["text"]
        }
    ]
)

print(response.choices[0].message.content)

