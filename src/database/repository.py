import sqlite3
from pathlib import Path
from datetime import datetime


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "data" / "knowledge_gaps.db"


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():
    """
    Create the knowledge_gaps table if it does not exist.
    """

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS knowledge_gaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_query TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'OPEN',
            source TEXT NOT NULL DEFAULT 'RAG_NOT_FOUND',
            created_at TEXT NOT NULL,
            occurrence_count INTEGER NOT NULL DEFAULT 1
        )
        """
    )

    connection.commit()

    connection.close()


# ==========================================
# NORMALIZE CUSTOMER QUERY
# ==========================================

def normalize_query(query: str) -> str:
    """
    Normalize a customer query for duplicate detection.

    Example:

    '  Does the product integrate with Shopify? '

    becomes:

    'does the product integrate with shopify?'
    """

    return " ".join(
        query.strip().lower().split()
    )


# ==========================================
# SAVE KNOWLEDGE GAP
# ==========================================

def save_knowledge_gap(query: str) -> str:
    """
    Save a customer query that was not found in
    the internal RAG knowledge base.

    If the same query already exists:

    - Do not create a duplicate record.
    - Increment occurrence_count.
    """

    initialize_database()

    normalized_query = normalize_query(query)

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    # Check whether the query already exists
    cursor.execute(
        """
        SELECT id, occurrence_count
        FROM knowledge_gaps
        WHERE LOWER(TRIM(customer_query)) = ?
        """,
        (normalized_query,)
    )

    existing_record = cursor.fetchone()

    # ==========================================
    # QUERY ALREADY EXISTS
    # ==========================================

    if existing_record:

        record_id = existing_record[0]

        current_occurrence_count = existing_record[1]

        new_occurrence_count = (
            current_occurrence_count + 1
        )

        cursor.execute(
            """
            UPDATE knowledge_gaps
            SET occurrence_count = ?
            WHERE id = ?
            """,
            (
                new_occurrence_count,
                record_id
            )
        )

        connection.commit()

        connection.close()

        return (
            "Knowledge gap already exists. "
            f"Record ID: {record_id}. "
            f"Occurrence count: {new_occurrence_count}"
        )

    # ==========================================
    # CREATE NEW KNOWLEDGE GAP
    # ==========================================

    created_at = datetime.now().isoformat()

    cursor.execute(
        """
        INSERT INTO knowledge_gaps (
            customer_query,
            status,
            source,
            created_at,
            occurrence_count
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            query,
            "OPEN",
            "RAG_NOT_FOUND",
            created_at,
            1
        )
    )

    connection.commit()

    record_id = cursor.lastrowid

    connection.close()

    return (
        "Knowledge gap registered successfully. "
        f"Record ID: {record_id}. "
        "Occurrence count: 1"
    )


# ==========================================
# GET ALL KNOWLEDGE GAPS
# ==========================================

def get_knowledge_gaps():
    """
    Retrieve all knowledge gaps.

    Results are ordered by:

    1. Highest occurrence count
    2. Most recently created
    """

    initialize_database()

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            customer_query,
            status,
            source,
            created_at,
            occurrence_count
        FROM knowledge_gaps
        ORDER BY
            occurrence_count DESC,
            created_at DESC
        """
    )

    records = cursor.fetchall()

    connection.close()

    return records


# ==========================================
# DISPLAY KNOWLEDGE GAPS
# ==========================================

if __name__ == "__main__":

    records = get_knowledge_gaps()

    print("\n" + "=" * 90)
    print("CUSTOMER SUPPORT KNOWLEDGE GAPS")
    print("=" * 90)

    if not records:

        print("\nNo knowledge gaps found.")

    else:

        for record in records:

            print(f"\nRecord ID: {record[0]}")

            print(f"Query: {record[1]}")

            print(f"Status: {record[2]}")

            print(f"Source: {record[3]}")

            print(f"Created At: {record[4]}")

            print(
                f"Occurrence Count: {record[5]}"
            )

            print("-" * 90)