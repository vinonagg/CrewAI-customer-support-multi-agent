from pathlib import Path

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings


# Load environment variables
load_dotenv()


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# FAISS vector database path
VECTORSTORE_PATH = BASE_DIR / "vectorstore" / "faiss_index"


def get_vector_store():
    """Load the existing FAISS vector database."""

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vector_store = FAISS.load_local(
        str(VECTORSTORE_PATH),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def search_knowledge_base(query: str, k: int = 3):
    """Search the knowledge base and return relevant documents."""

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    return results


if __name__ == "__main__":

    test_query = "How can I reset my password?"

    results = search_knowledge_base(test_query)

    print(f"\nQuery: {test_query}\n")

    for index, (document, score) in enumerate(results, start=1):

        print(f"Result {index}")
        print(f"Score: {score}")
        print("Content:")
        print(document.page_content)
        print("-" * 50)