import json

from crewai.tools import tool

from src.rag.retriever import search_knowledge_base


# ==========================================
# RAG CONFIDENCE THRESHOLD
# ==========================================

RAG_SCORE_THRESHOLD = 1.20


# ==========================================
# INTERNAL KNOWLEDGE BASE SEARCH TOOL
# ==========================================

@tool("Internal Knowledge Base Search")
def rag_tool(query: str) -> str:
    """
    Search the internal customer support knowledge base.

    Returns a structured JSON response.

    Output format:

    {
        "status": "FOUND" or "NOT_FOUND",
        "score": float,
        "context": string
    }

    IMPORTANT:
    Lower FAISS distance scores indicate better matches.
    """

    results = search_knowledge_base(query)

    # ------------------------------------------
    # NO RESULTS
    # ------------------------------------------

    if not results:

        return json.dumps(
            {
                "status": "NOT_FOUND",
                "score": None,
                "context": ""
            }
        )

    # ------------------------------------------
    # GET BEST RESULT
    # ------------------------------------------

    best_result = results[0]

    # Your retriever returns:
    #
    # (Document, score)
    #

    best_document = best_result[0]

    # Extract the actual text from LangChain Document
    best_content = best_document.page_content

    # Convert numpy.float32 to normal Python float
    best_score = float(best_result[1])

    print(f"\nBest RAG score: {best_score}")

    # ------------------------------------------
    # KNOWLEDGE FOUND
    # ------------------------------------------

    if best_score <= RAG_SCORE_THRESHOLD:

        return json.dumps(
            {
                "status": "FOUND",
                "score": best_score,
                "context": best_content
            }
        )

    # ------------------------------------------
    # KNOWLEDGE NOT FOUND
    # ------------------------------------------

    return json.dumps(
        {
            "status": "NOT_FOUND",
            "score": best_score,
            "context": ""
        }
    )


# ==========================================
# TEST THE TOOL
# ==========================================

if __name__ == "__main__":

    test_queries = [
        "What is the refund policy?",
        "Does the product integrate with Shopify?"
    ]

    for query in test_queries:

        print("\n" + "=" * 60)

        print(f"Customer Query: {query}")

        result = rag_tool.run(query)

        print("\nStructured RAG Result:")

        print(result)