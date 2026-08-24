# CrewAI Customer Support Multi-Agent System

An AI-powered customer support system built with **CrewAI**, **RAG**,
**FAISS**, **OpenAI**, **SerpAPI**, **SQLite**, and **Streamlit**.

The application follows a **RAG-first multi-agent architecture**:

1.  Customer queries are searched against an internal knowledge base.
2.  A query rewriter resolves follow-up questions using conversation
    context.
3.  If the answer is found, the RAG Agent generates a response using
    only internal knowledge.
4.  If the answer is not found, the original query is registered as a
    knowledge gap.
5.  A Web Agent uses SerpAPI as a fallback to search for relevant
    information.

------------------------------------------------------------------------

## Architecture

``` text
                         CUSTOMER QUERY
                                │
                                ▼
                     QUERY REWRITER AGENT
                                │
                                ▼
                     RESOLVED STANDALONE QUERY
                                │
                                ▼
                           RAG TOOL
                                │
                    ┌───────────┴───────────┐
                    │                       │
                  FOUND                 NOT_FOUND
                    │                       │
                    ▼                       ▼
                RAG AGENT              LOGGER AGENT
                    │                       │
                    │                       ▼
                    │               REPOSITORY TOOL
                    │                       │
                    │                       ▼
                    │                   SQLITE DB
                    │
                    ▼
               FINAL ANSWER

            NOT_FOUND PATH CONTINUES
                    │
                    ▼
                 WEB AGENT
                    │
                    ▼
              WEB SEARCH TOOL
                    │
                    ▼
                  SERPAPI
                    │
                    ▼
                FINAL ANSWER
```

------------------------------------------------------------------------

## Key Features

-   Multi-agent architecture using CrewAI
-   RAG-first query routing
-   FAISS vector database for semantic search
-   OpenAI embeddings for document retrieval
-   Query rewriting for follow-up questions
-   Conversation-aware customer queries
-   Web search fallback using SerpAPI
-   SQLite knowledge-gap repository
-   Duplicate query tracking with occurrence counts
-   Streamlit chat interface
-   `@tool`-based custom tools for RAG, web search, and repository
    operations

------------------------------------------------------------------------

## Project Structure

``` text
CrewAI-customer-support-multi-agent/
│
├── app.py
├── streamlit_app.py
├── requirements.txt
├── README.md
├── .gitignore
├── knowledge_base/
│   └── customer_support.txt
│
└── src/
    ├── agents/
    │   ├── rag_agent.py
    │   ├── web_agent.py
    │   ├── logger_agent.py
    │   └── query_rewriter_agent.py
    │
    ├── tools/
    │   ├── rag_tool.py
    │   ├── web_search_tool.py
    │   ├── repository_tool.py
    │   └── query_resolver_tool.py
    │
    ├── rag/
    │   ├── ingest.py
    │   ├── retriever.py
    │   └── vector_store.py
    │
    ├── database/
    │   └── repository.py
    │
    ├── flows/
    │   └── customer_support_flow.py
    │
    └── schemas/
        └── response_models.py
```

------------------------------------------------------------------------

## How It Works

### 1. Customer submits a question

Example:

``` text
What is the refund policy?
```

### 2. Query Rewriter Agent resolves context

For follow-up questions:

``` text
User: What is the refund policy?
Assistant: Customers can request a refund within 30 days of purchase.

User: How do I request it?
```

The system resolves the follow-up into:

``` text
How do I request a refund?
```

### 3. RAG Tool searches the internal knowledge base

The resolved query is embedded and searched against the FAISS vector
store.

The RAG tool returns a structured response similar to:

``` json
{
  "status": "FOUND",
  "score": 0.775,
  "context": "Relevant knowledge base content"
}
```

Or:

``` json
{
  "status": "NOT_FOUND",
  "score": 1.60,
  "context": ""
}
```

### 4. RAG Agent answers when knowledge is found

The RAG Agent generates a concise customer support response using only
the retrieved internal context.

### 5. Logger Agent records knowledge gaps

If the information is unavailable internally, the original customer
query is registered in SQLite.

The repository tracks:

-   Record ID
-   Customer query
-   Status
-   Source
-   Created timestamp
-   Occurrence count

Repeated unanswered questions increase the occurrence count instead of
creating unnecessary duplicate records.

### 6. Web Agent searches for a fallback answer

The Web Agent uses the Web Search Tool and SerpAPI to find relevant
information when the internal knowledge base does not contain an answer.

------------------------------------------------------------------------

## Technology Stack

  Technology      Purpose
  --------------- ---------------------------------
  Python          Core programming language
  CrewAI          Multi-agent orchestration
  OpenAI          LLM and embeddings
  LangChain       RAG components
  FAISS           Vector similarity search
  SerpAPI         Web search fallback
  SQLite          Knowledge-gap repository
  Streamlit       Chat interface
  python-dotenv   Environment variable management

------------------------------------------------------------------------

## Installation

### 1. Clone the repository

``` bash
git clone https://github.com/vinonagg/CrewAI-customer-support-multi-agent.git
cd CrewAI-customer-support-multi-agent
```

### 2. Create a virtual environment

``` bash
python3 -m venv venv
```

Activate it on macOS/Linux:

``` bash
source venv/bin/activate
```

On Windows:

``` bash
venv\Scripts\activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## Environment Variables

Create a `.env` file in the project root:

``` text
OPENAI_API_KEY=your_openai_api_key
SERPAPI_API_KEY=your_serpapi_api_key
```

> **Security note:** Never commit your `.env` file or API keys to
> GitHub.

------------------------------------------------------------------------

## Build the FAISS Vector Store

Add or update customer support content inside:

``` text
knowledge_base/
```

Then run:

``` bash
python src/rag/ingest.py
```

This process:

1.  Loads the knowledge base documents.
2.  Splits documents into chunks.
3.  Generates embeddings.
4.  Creates the FAISS vector store.

------------------------------------------------------------------------

## Run the Terminal Application

``` bash
python app.py
```

Example:

``` text
Customer: What is the refund policy?
```

Type `exit` or `quit` to stop the application.

------------------------------------------------------------------------

## Run the Streamlit Application

``` bash
streamlit run streamlit_app.py
```

Open the local URL displayed in your terminal.

------------------------------------------------------------------------

## Example Workflows

### Internal Knowledge Found

``` text
Customer Question
        │
        ▼
     RAG Tool
        │
      FOUND
        │
        ▼
    RAG Agent
        │
        ▼
   Customer Answer
```

Example:

``` text
Customer: What is the refund policy?
```

The system retrieves the relevant internal refund policy and generates
the response.

### Knowledge Not Found

``` text
Customer Question
        │
        ▼
     RAG Tool
        │
    NOT_FOUND
        │
        ├──────────────► Logger Agent
        │                      │
        │                      ▼
        │                 SQLite DB
        │
        ▼
     Web Agent
        │
        ▼
      SerpAPI
        │
        ▼
   Customer Answer
```

Example:

``` text
Customer: Does the product integrate with Shopify?
```

The query is registered as a knowledge gap before the system uses web
search as a fallback.

------------------------------------------------------------------------

## Knowledge Gap Management

The knowledge-gap repository helps identify missing information in the
internal support knowledge base.

For example:

``` text
Record ID: 1
Query: Does the product integrate with Shopify?
Status: OPEN
Source: RAG_NOT_FOUND
Occurrence Count: 2
```

This enables support teams to identify frequently asked questions and
prioritize knowledge base improvements.

------------------------------------------------------------------------

## Future Improvements

-   Persistent conversation memory
-   Session-based chat history
-   Hybrid search with keyword and vector retrieval
-   Reranking of retrieved documents
-   Confidence scoring
-   Human-in-the-loop escalation
-   Support ticket creation
-   Email and Slack integration
-   FastAPI backend
-   Docker containerization
-   Cloud deployment
-   Monitoring and observability

------------------------------------------------------------------------

## Author

**Vinoth Nagarajan**

AI \| Generative AI \| Agentic AI \| RAG \| Automation \| Program &
Delivery Management

GitHub: https://github.com/vinonagg

------------------------------------------------------------------------

## License

This project is intended for learning, experimentation, and portfolio
purposes.
