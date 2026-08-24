import json

from crewai import Agent, Task, Crew

from src.agents.rag_agent import rag_agent
from src.agents.web_agent import web_agent
from src.agents.logger_agent import logger_agent

from src.tools.rag_tool import rag_tool


# ==========================================================
# CONTEXT RESOLUTION AGENT
# ==========================================================

context_agent = Agent(
    role="Customer Conversation Context Resolver",

    goal=(
        "Understand the customer's current question using the "
        "previous conversation history and resolve references such "
        "as 'it', 'this', 'that', 'they', or other follow-up wording."
    ),

    backstory=(
        "You are responsible for understanding customer follow-up "
        "questions. You analyze the previous conversation and rewrite "
        "the current question into a complete standalone question "
        "without changing its original meaning."
    ),

    verbose=True,
    allow_delegation=False
)


# ==========================================================
# MAIN CUSTOMER SUPPORT FLOW
# ==========================================================

def run_customer_support_flow(
    customer_query: str,
    conversation_history: str = ""
):

    print("\n" + "=" * 60)
    print("CUSTOMER SUPPORT MULTI-AGENT FLOW")
    print("=" * 60)

    # ======================================================
    # STEP 0 — RESOLVE CONVERSATION CONTEXT
    # ======================================================

    resolved_query = customer_query

    if conversation_history:

        print("\n" + "=" * 60)
        print("STEP 0: RESOLVING CONVERSATION CONTEXT")
        print("=" * 60)

        context_task = Task(
            description=f"""
            Analyze the conversation history and the customer's
            current question.

            Conversation History:
            ---------------------
            {conversation_history}

            Current Customer Question:
            --------------------------
            {customer_query}

            Rewrite the current question into a complete standalone
            question only if it depends on the previous conversation.

            Resolve references such as:

            - it
            - this
            - that
            - they
            - how do I request it?
            - how do I do that?

            IMPORTANT RULES:

            1. Preserve the customer's original intent.

            2. Do not answer the question.

            3. Do not add new information.

            4. Return ONLY the resolved standalone customer question.

            Example:

            Conversation History:
            User: What is the refund policy?

            Current Question:
            How do I request it?

            Output:
            How do I request a refund?
            """,

            expected_output=(
                "Only the complete standalone customer question."
            ),

            agent=context_agent
        )

        context_crew = Crew(
            agents=[context_agent],
            tasks=[context_task],
            verbose=True
        )

        context_result = context_crew.kickoff()

        resolved_query = str(context_result).strip()

        print("\nORIGINAL QUERY:")
        print(customer_query)

        print("\nRESOLVED QUERY:")
        print(resolved_query)

    else:

        print("\nNo conversation history available.")
        print("Using original customer query.")

    # ======================================================
    # STEP 1 — SEARCH INTERNAL KNOWLEDGE BASE
    # ======================================================

    print("\n" + "=" * 60)
    print("STEP 1: SEARCHING INTERNAL KNOWLEDGE BASE")
    print("=" * 60)

    # Run RAG using the resolved query
    rag_result = rag_tool.run(resolved_query)

    # Convert JSON string into Python dictionary
    rag_data = json.loads(rag_result)

    rag_status = rag_data["status"]
    rag_score = rag_data["score"]
    rag_context = rag_data["context"]

    print("\nRAG STATUS:")
    print(rag_status)

    print("\nRAG SCORE:")
    print(rag_score)

    # ======================================================
    # ROUTE 1 — KNOWLEDGE FOUND
    # ======================================================

    if rag_status == "FOUND":

        print("\nQuery found in internal knowledge base.")

        rag_task = Task(
            description=f"""
            Answer the customer's question using ONLY the
            internal knowledge base context provided below.

            Customer Question:
            {resolved_query}

            Internal Knowledge Base Context:
            {rag_context}

            Provide a clear, concise, and helpful customer
            support answer.

            IMPORTANT RULES:

            1. Use only the provided knowledge base context.

            2. Do not use external information.

            3. Do not invent information.

            4. Answer the customer directly.

            5. Do not mention that you are using a RAG system
               or internal knowledge base.
            """,

            expected_output=(
                "A clear and helpful customer support answer based "
                "only on the provided internal knowledge base."
            ),

            agent=rag_agent
        )

        rag_crew = Crew(
            agents=[rag_agent],
            tasks=[rag_task],
            verbose=True
        )

        rag_answer = rag_crew.kickoff()

        return {
            "source": "RAG",
            "status": rag_status,
            "score": rag_score,
            "original_query": customer_query,
            "resolved_query": resolved_query,
            "answer": str(rag_answer).strip()
        }

    # ======================================================
    # ROUTE 2 — KNOWLEDGE NOT FOUND
    # ======================================================

    print("\nKnowledge not found in internal knowledge base.")

    # ======================================================
    # STEP 2 — REGISTER KNOWLEDGE GAP
    # ======================================================

    print("\n" + "=" * 60)
    print("STEP 2: REGISTERING KNOWLEDGE GAP")
    print("=" * 60)

    logger_task = Task(
        description=f"""
        The following customer query was not found in the
        internal knowledge base:

        Original Customer Query:
        {customer_query}

        Resolved Customer Query:
        {resolved_query}

        Register the EXACT resolved customer query using the
        Knowledge Gap Repository tool.

        Do not modify or rewrite the query.

        The query should be registered so the organization can
        identify missing knowledge base content.
        """,

        expected_output=(
            "Confirmation that the knowledge gap was registered "
            "or that an existing knowledge gap occurrence was updated."
        ),

        agent=logger_agent
    )

    logger_crew = Crew(
        agents=[logger_agent],
        tasks=[logger_task],
        verbose=True
    )

    logger_result = logger_crew.kickoff()

    print("\nLOGGER RESULT:")
    print(logger_result)

    # ======================================================
    # STEP 3 — SEARCH THE WEB
    # ======================================================

    print("\n" + "=" * 60)
    print("STEP 3: SEARCHING THE WEB")
    print("=" * 60)

    web_task = Task(
        description=f"""
        Answer the following customer question using web search.

        Customer Question:
        {resolved_query}

        You MUST use the Web Search tool.

        Follow these rules strictly:

        1. Prioritize official and reliable sources.

        2. If reliable information is available, provide a
           concise and accurate answer.

        3. If the question refers to a specific product,
           service, or company that is not clearly identified,
           ask the customer for clarification.

        4. Do not invent information.

        5. Return exactly NOT_FOUND only when no reliable
           or relevant information can be found.

        IMPORTANT:

        Do not provide an explanation followed by NOT_FOUND.
        Do not mention internal agents or system architecture.
        Answer naturally as a customer support assistant.
        """,

        expected_output=(
            "A useful answer based on reliable web sources, "
            "a clarification request, or exactly NOT_FOUND."
        ),

        agent=web_agent
    )

    web_crew = Crew(
        agents=[web_agent],
        tasks=[web_task],
        verbose=True
    )

    web_answer = web_crew.kickoff()

    return {
        "source": "WEB",
        "status": rag_status,
        "score": rag_score,
        "original_query": customer_query,
        "resolved_query": resolved_query,
        "logger_result": str(logger_result).strip(),
        "answer": str(web_answer).strip()
    }


# ==========================================================
# LOCAL TEST
# ==========================================================

if __name__ == "__main__":

    test_history = """
User: What is the refund policy?

Assistant: Customers can request a refund within 30 days of
purchase. Refund requests can be submitted through the customer
support portal.
"""

    test_query = "How do I request it?"

    result = run_customer_support_flow(
        customer_query=test_query,
        conversation_history=test_history
    )

    print("\n" + "=" * 60)
    print("FINAL RESULT")
    print("=" * 60)

    print(f"\nOriginal Query: {result['original_query']}")

    print(f"\nResolved Query: {result['resolved_query']}")

    print(f"\nSource: {result['source']}")

    print(f"\nRAG Status: {result['status']}")

    print(f"\nRAG Score: {result['score']}")

    print("\nAnswer:")
    print(result["answer"])