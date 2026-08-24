from crewai.tools import tool

from src.database.repository import save_knowledge_gap


@tool("Knowledge Gap Repository")
def repository_tool(query: str) -> str:
    """
    Register a customer query that could not be answered
    using the internal knowledge base.

    Use this tool only when the internal RAG knowledge base
    does not contain the required information.

    Args:
        query: The customer's unanswered question.

    Returns:
        Confirmation that the knowledge gap was registered.
    """

    result = save_knowledge_gap(query)

    return result


if __name__ == "__main__":

    test_query = "Does the product integrate with Shopify?"

    result = repository_tool.run(test_query)

    print("\nRepository Tool Result:")
    print(result)