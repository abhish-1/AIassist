import chromadb
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name = "my_collection")


collection.add(
    ids = ["1", "2", "3"],
    documents=[
        "The company provides 20 days of leaves ina  year time",
        "the company's name goes by hudson river trading",
        "The company is based in New York City"
    ]
)
def getDetails(query):
    print()
    print()
    result = collection.query(
        query_texts = [query],
        n_results = 1
    )
    return(result)