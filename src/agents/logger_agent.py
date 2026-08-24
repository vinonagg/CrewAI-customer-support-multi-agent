from crewai import Agent

from src.tools.repository_tool import repository_tool


logger_agent = Agent(
    role="Customer Support Knowledge Gap Manager",

    goal=(
        "Register customer questions that cannot be answered "
        "using the internal knowledge base so the support team "
        "can improve the knowledge base."
    ),

    backstory=(
        "You are responsible for tracking gaps in the company's "
        "customer support knowledge base. "
        "Whenever a customer question is not available in the "
        "internal knowledge base, you register the original "
        "customer query in the knowledge gap repository. "
        "You do not modify or rewrite the customer's question."
    ),

    tools=[repository_tool],

    verbose=True,

    allow_delegation=False
)