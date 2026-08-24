import os

from dotenv import load_dotenv
from crewai.tools import tool
from serpapi import Client


load_dotenv()


@tool("Web Search")
def web_search_tool(query: str) -> str:
    """
    Search the web using SerpAPI.

    Use this tool when the requested information is not available
    in the internal customer support knowledge base.

    Args:
        query: The search query.

    Returns:
        Relevant search results from the web.
    """

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        return "WEB_SEARCH_ERROR: SERPAPI_KEY not found."

    try:
        client = Client(api_key=api_key)

        results = client.search(
            {
                "engine": "google",
                "q": query,
                "num": 5
            }
        )

        organic_results = results.get("organic_results", [])

        if not organic_results:
            return "NO_WEB_RESULTS_FOUND"

        response = []

        for index, result in enumerate(
            organic_results[:5],
            start=1
        ):
            title = result.get("title", "No title")
            snippet = result.get("snippet", "No description")
            link = result.get("link", "No link")

            response.append(
                f"""
Result {index}

Title: {title}

Snippet: {snippet}

Source: {link}
"""
            )

        return "\n".join(response)

    except Exception as error:
        return f"WEB_SEARCH_ERROR: {str(error)}"
if __name__ == "__main__":

    query = "Does the product integrate with Shopify?"

    result = web_search_tool.run(query)

    print("\nCustomer Query:")
    print(query)

    print("\nWeb Search Result:")
    print(result)