from openai import OpenAI
import numpy as np
import os
import json
from os import getenv
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API")
)

def addEmbeddings(chunks):
    embedding_model = getenv("TEXT_EMBEDDING_MODEL")
    for start in range(0, len(chunks), 3):
        batch = chunks[start:start + 3]
        response = client.embeddings.create(
            model=embedding_model,
            input=[chunk["text"] for chunk in batch]
        )
        for item in response.data:
            batch[item.index]["embedding"] = item.embedding
    return chunks

# takes up all the files that are present in the folder and appends them in a single file in a dictionary form as source : , content:
def load_documents(folder_path):
    documents = []
    for name in sorted(os.listdir(folder_path)):
        if not name.endswith(".txt"):
            continue
        path = os.path.join(folder_path, name)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            documents.append({
                "source": name,
                "content": content})
    return makeChunks(documents)

def makeChunks(documents, chunk_size=100):
    chunks = []
    for doc in documents:
        for start in range(0, len(doc["content"]), chunk_size):
            chunks.append({
                "source": doc["source"],
                "text": doc["content"][start:start + chunk_size]
            })
            
    return addEmbeddings(chunks) 


def getRelevantDocuments(query): #returns top 3 relevant chunks related to the query.
    embedding_model = getenv("TEXT_EMBEDDING_MODEL")
    # checks if the file exists or not already that has the embedding wrna phir s bnana pdega.
    if os.path.exists("embeddings.json"):
        with open("embeddings.json", "r", encoding="utf-8") as f:
            content=f.read()

    else:
        content = ""

    if(not content.strip()): # runs if content is blank or has only whitespaces.
        chunks = load_documents(getenv("KNOWLEDGE_FOLDER")) # its  a chain function returns you the embedding of chunks of 100 words at one time.
        # okay so we are creating the embedding of the chunk in this file "embedding.json"
        with open ("embeddings.json", "w", encoding="utf-8") as f:
            json.dump(chunks,f)

    else:
        chunks = json.loads(content)

    response = client.embeddings.create(
        model=embedding_model,
        input=query
    )
    queryEmbedding = response.data[0].embedding
    results = []
    for chunk in chunks:
        score = np.dot(queryEmbedding, chunk["embedding"]) / (
            np.linalg.norm(queryEmbedding) * np.linalg.norm(chunk["embedding"])
        )
        results.append({
            "score": float(score),
            "source": chunk["source"],
            "text": chunk["text"]
        })


    results.sort(key=lambda rec: rec["score"], reverse=True)
    return results[:3] 


