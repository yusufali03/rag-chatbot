import os
import chromadb
from openai import OpenAI
import html2text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Native Clients
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
chroma_client = chromadb.PersistentClient(path=os.getenv("CHROMA_DB_PATH"))

# Create or get a collection
collection = chroma_client.get_or_create_collection(name="uz_construction_legal")


def clean_html_content(file_path):
    """Removes HTML junk from the .doc file while keeping the text and adds tables to markdown."""
    with open(file_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    h = html2text.HTML2Text()
    h.ignore_links = True
    h.bypass_tables = False
    h.body_width = 0

    markdown_text = h.handle(html_content)

    # cleaning extra empty lines
    cleaned_text = "\n".join(line for line in markdown_text.splitlines() if line.strip())

    return cleaned_text


def get_embedding(text):
    """Generate embedding using the OpenAI client directly."""
    response = client.embeddings.create(
        input=[text],
        model=os.getenv("EMBEDDING_MODEL")
    )
    return response.data[0].embedding


def chunk_text(text, size=1500):
    """Simple manual chunking logic."""
    return [text[i:i + size] for i in range(0, len(text), size)]


def run_ingestion():
    docs_folder = os.getenv("DOCS_DIRECTORY")

    for filename in os.listdir(docs_folder):
        if filename.endswith(".doc") or filename.endswith(".docx"):
            print(f"Processing: {filename}")
            file_path = os.path.join(docs_folder, filename)

            # 1. Clean the text
            full_text = clean_html_content(file_path)

            # 2. Split into chunks
            chunks = chunk_text(full_text)

            # 3. Embed and Add to ChromaDB
            for i, chunk in enumerate(chunks):
                # We use a unique ID for each chunk: filename + index
                chunk_id = f"{filename}_{i}"
                embedding = get_embedding(chunk)

                collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{"source": filename, "chunk_index": i}]
                )
    print("Ingestion Complete!")


if __name__ == "__main__":
    run_ingestion()