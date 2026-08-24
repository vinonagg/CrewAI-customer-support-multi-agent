import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS


# Load environment variables from .env
load_dotenv()


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Knowledge base location
KNOWLEDGE_BASE_PATH = BASE_DIR / "knowledge_base"

# FAISS vector database location
VECTORSTORE_PATH = BASE_DIR / "vectorstore" / "faiss_index"


def load_documents():
    """Load all .txt documents from the knowledge base."""

    documents = []

    for file_path in KNOWLEDGE_BASE_PATH.glob("*.txt"):
        loader = TextLoader(
            str(file_path),
            encoding="utf-8"
        )

        documents.extend(loader.load())

    return documents


def split_documents(documents):
    """Split documents into smaller chunks."""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def create_vector_store(chunks):
    """Create embeddings and store them in FAISS."""

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    VECTORSTORE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_store.save_local(
        str(VECTORSTORE_PATH)
    )

    return vector_store


def main():

    print("Loading documents...")

    documents = load_documents()

    print(f"Documents loaded: {len(documents)}")

    print("Splitting documents into chunks...")

    chunks = split_documents(documents)

    print(f"Chunks created: {len(chunks)}")

    print("Creating embeddings and FAISS vector database...")

    create_vector_store(chunks)

    print("FAISS vector database created successfully!")


if __name__ == "__main__":
    main()