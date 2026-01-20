import os
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize Native Clients
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
chroma_client = chromadb.PersistentClient(path=os.getenv("CHROMA_DB_PATH"))
collection = chroma_client.get_collection(name="uz_construction_legal")


def search_legal_docs(query: str):
    """
    Searches the Uzbekistan construction database for legal resolutions and rules.
    """
    # 1. Embed the user's question
    response = client.embeddings.create(
        input=[query],
        model=os.getenv("EMBEDDING_MODEL")
    )
    query_embedding = response.data[0].embedding

    # 2. Query ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3,
        include=["documents", "metadatas"]
    )

    formatted_results = []

    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):

        source_name = meta.get("source", "Unknown")

        formatted_results.append(f"SOURCE: {source_name}\nCONTENT: {doc}")

    # Combine the top results into one string for the AI to read
    return "\n\n--\n\n".join(formatted_results)