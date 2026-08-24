import streamlit as st
from dotenv import load_dotenv

from src.flows.customer_support_flow import (
    run_customer_support_flow
)


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="centered"
)


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("🤖 AI Customer Support Agent")

st.caption(
    "Ask a question. The system searches the internal "
    "knowledge base first and falls back to web search "
    "when required."
)


# ==========================================
# INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        # Show processing details only for assistant messages
        if message["role"] == "assistant":

            if "details" in message:

                with st.expander("View Processing Details"):

                    st.write(
                        f"**Source:** "
                        f"{message['details']['source']}"
                    )

                    st.write(
                        f"**RAG Status:** "
                        f"{message['details']['status']}"
                    )

                    st.write(
                        f"**RAG Score:** "
                        f"{message['details']['score']}"
                    )


# ==========================================
# CUSTOMER CHAT INPUT
# ==========================================

customer_query = st.chat_input(
    "Ask your customer support question..."
)


# ==========================================
# PROCESS CUSTOMER QUESTION
# ==========================================

if customer_query:

    # --------------------------------------
    # DISPLAY USER MESSAGE
    # --------------------------------------

    with st.chat_message("user"):

        st.write(customer_query)

    # Store user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": customer_query
        }
    )


    # --------------------------------------
    # PROCESS QUERY
    # --------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "AI agents are processing your request..."
        ):

            try:

                result = run_customer_support_flow(
                    customer_query
                )

                answer = result["answer"]

                st.write(answer)

                # ----------------------------------
                # PROCESSING DETAILS
                # ----------------------------------

                with st.expander(
                    "View Processing Details"
                ):

                    st.write(
                        f"**Source:** {result['source']}"
                    )

                    st.write(
                        f"**RAG Status:** "
                        f"{result['status']}"
                    )

                    st.write(
                        f"**RAG Score:** "
                        f"{result['score']}"
                    )


                # ----------------------------------
                # STORE ASSISTANT RESPONSE
                # ----------------------------------

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "details": {
                            "source": result["source"],
                            "status": result["status"],
                            "score": result["score"]
                        }
                    }
                )


            except Exception as error:

                error_message = (
                    "An error occurred while processing "
                    "your request."
                )

                st.error(error_message)

                st.exception(error)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )