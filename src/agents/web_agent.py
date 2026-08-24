from crewai import Agent

from src.tools.web_search_tool import web_search_tool


web_agent = Agent(
    role="Customer Support Web Research Specialist",

    goal=(
        "Find accurate and useful answers for customer questions "
        "that cannot be answered using the internal knowledge base."
    ),

    backstory=(
        "You are an expert customer support web research specialist. "
        "You search reliable web sources and prioritize official "
        "documentation whenever possible. "
        "You never invent information."
    ),

    tools=[web_search_tool],

    verbose=True,

    allow_delegation=False
)