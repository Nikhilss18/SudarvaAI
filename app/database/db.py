
import sqlite3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BASE_DIR / "data" / "supportiq.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# DATABASE INITIALIZATION AND SAFE MIGRATION
# ============================================================

def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_message TEXT NOT NULL,
                predicted_intent TEXT,
                category TEXT,
                sentiment TEXT,
                priority TEXT,
                summary TEXT,
                suggested_response TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Existing and new database fields
        new_columns = {
            "confidence": "REAL",
            "probability_gap": "REAL",
            "model": "TEXT",
            "confidence_method": "TEXT",
            "analysis_status": "TEXT",
            "clarification_needed": "INTEGER NOT NULL DEFAULT 0",
            "clarification_question": "TEXT",
            "entities": "TEXT"
        }

        # Inspect existing database columns
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(tickets)"
            ).fetchall()
        }

        # Add only missing columns
        for column_name, column_type in new_columns.items():

            if column_name not in existing_columns:

                connection.execute(
                    f"""
                    ALTER TABLE tickets
                    ADD COLUMN {column_name} {column_type}
                    """
                )

        connection.commit()


# ============================================================
# SAVE CUSTOMER TICKET
# ============================================================

def save_ticket(result):

    # Convert extracted entities into JSON
    entities_json = json.dumps(
        result.get("entities", {}),
        ensure_ascii=False
    )

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO tickets (
                customer_message,
                predicted_intent,
                category,
                sentiment,
                priority,
                summary,
                suggested_response,
                confidence,
                probability_gap,
                model,
                confidence_method,
                analysis_status,
                clarification_needed,
                clarification_question,
                entities
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            result["customer_message"],
            result.get("predicted_intent"),
            result.get("category"),
            result.get("sentiment"),
            result.get("priority"),
            result.get("summary"),
            result.get("suggested_response"),
            result.get("confidence"),
            result.get("probability_gap"),
            result.get("model"),
            result.get("confidence_method"),
            result.get("analysis_status", "completed"),
            int(bool(result.get("clarification_needed", False))),
            result.get("clarification_question"),
            entities_json
        ))

        return cursor.lastrowid


# ============================================================
# RETRIEVE ALL CUSTOMER TICKETS
# ============================================================

def get_all_tickets():

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM tickets
            ORDER BY created_at DESC, id DESC
        """).fetchall()

        tickets = []

        for row in rows:

            ticket = dict(row)

            # Convert JSON back into a Python dictionary
            try:
                ticket["entities"] = json.loads(
                    ticket.get("entities") or "{}"
                )

            except (json.JSONDecodeError, TypeError):
                ticket["entities"] = {}

            tickets.append(ticket)

        return tickets
    
# ============================================================
# CUSTOMER CONTEXT - REPEAT ISSUE DETECTION
# ============================================================

def get_customer_context(entities, exclude_ticket_id=None, limit=10):
    """
    Find previous tickets matching the current message's
    order IDs or payment references.

    This matches reference numbers only. It does not identify
    or verify a customer's personal identity.
    """

    if not isinstance(entities, dict):
        entities = {}

    match_fields = ["order_id", "payment_reference"]

    current_references = {}

    for field in match_fields:
        values = entities.get(field, [])

        if not isinstance(values, list):
            values = [values]

        normalized_values = {
            str(value).strip().casefold()
            for value in values
            if value and str(value).strip()
        }

        if normalized_values:
            current_references[field] = normalized_values

    if not current_references:
        return {
            "is_repeat_customer_issue": False,
            "related_ticket_count": 0,
            "matching_references": {},
            "related_tickets": []
        }

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM tickets
            ORDER BY created_at DESC, id DESC
        """).fetchall()

    related_tickets = []

    for row in rows:

        ticket = dict(row)

        if exclude_ticket_id is not None:
            if ticket["id"] == exclude_ticket_id:
                continue

        try:
            previous_entities = json.loads(
                ticket.get("entities") or "{}"
            )
        except (json.JSONDecodeError, TypeError):
            previous_entities = {}

        if not isinstance(previous_entities, dict):
            continue

        matched_references = {}

        for field, current_values in current_references.items():

            previous_values = previous_entities.get(field, [])

            if not isinstance(previous_values, list):
                previous_values = [previous_values]

            previous_values = {
                str(value).strip().casefold()
                for value in previous_values
                if value and str(value).strip()
            }

            common_values = current_values.intersection(
                previous_values
            )

            if common_values:
                matched_references[field] = sorted(common_values)

        if matched_references:

            related_tickets.append({
                "ticket_id": ticket["id"],
                "created_at": ticket.get("created_at"),
                "predicted_intent": ticket.get("predicted_intent"),
                "category": ticket.get("category"),
                "sentiment": ticket.get("sentiment"),
                "priority": ticket.get("priority"),
                "analysis_status": ticket.get("analysis_status"),
                "summary": ticket.get("summary"),
                "matching_references": matched_references
            })

            if len(related_tickets) >= limit:
                break

    all_matches = {}

    for field in current_references:
        matched_values = set()

        for ticket in related_tickets:
            matched_values.update(
                ticket["matching_references"].get(field, [])
            )

        if matched_values:
            all_matches[field] = sorted(matched_values)

    return {
        "is_repeat_customer_issue": len(related_tickets) > 0,
        "related_ticket_count": len(related_tickets),
        "matching_references": all_matches,
        "related_tickets": related_tickets
    }

