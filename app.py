from dotenv import load_dotenv

from src.flows.customer_support_flow import run_customer_support_flow


# Load environment variables from .env
load_dotenv()


def main():
    print("\n" + "=" * 70)
    print("AI CUSTOMER SUPPORT MULTI-AGENT SYSTEM")
    print("=" * 70)

    print("\nType your customer support question.")
    print("Type 'exit' or 'quit' to stop the application.\n")

    while True:

        # Get customer question
        customer_query = input("Customer: ").strip()

        # Exit condition
        if customer_query.lower() in ["exit", "quit"]:
            print("\nThank you for using AI Customer Support Agent.")
            print("Application closed.\n")
            break

        # Prevent empty queries
        if not customer_query:
            print("\nPlease enter a valid customer support question.\n")
            continue

        try:

            # Run the multi-agent customer support flow
            result = run_customer_support_flow(customer_query)

            # Display final response
            print("\n" + "=" * 70)
            print("FINAL CUSTOMER SUPPORT RESPONSE")
            print("=" * 70)

            print(f"\nCustomer Query:\n{customer_query}")

            print(f"\nSource:\n{result.get('source', 'UNKNOWN')}")

            print(f"\nRAG Status:\n{result.get('status', 'UNKNOWN')}")

            score = result.get("score")

            if score is not None:
                print(f"\nRAG Score:\n{score}")

            print("\nAnswer:")
            print(result.get("answer", "No answer was generated."))

            print("\n" + "=" * 70 + "\n")

        except Exception as error:

            print("\n" + "=" * 70)
            print("ERROR")
            print("=" * 70)

            print(f"\nAn error occurred:\n{str(error)}")

            print("\nPlease check the terminal logs and try again.\n")


if __name__ == "__main__":
    main()