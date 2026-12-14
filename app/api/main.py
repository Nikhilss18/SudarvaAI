
"""
SUDARVA AI
FastAPI Application

Endpoints:
GET  /
GET  /health
POST /analyze
GET  /tickets
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.ml.analyze import analyze_ticket

from app.database.db import (
    initialize_database,
    save_ticket,
    get_all_tickets
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

app = FastAPI(
    title="Sudarva AI API",
    description="AI-Powered Customer Intelligence Platform",
    version="1.1.0"
)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

@app.on_event("startup")
def startup():
    initialize_database()


# ============================================================
# REQUEST MODEL
# ============================================================

class TicketRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1,
        description="Customer support message"
    )


# ============================================================
# HOME ENDPOINT
# ============================================================

@app.get("/")
def home():

    return {
        "application": "Sudarva AI",
        "description": "AI-Powered Customer Intelligence Platform",
        "message": "Welcome to Sudarva AI API",
        "status": "running",
        "version": "1.1.0"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():

    return {
        "application": "Sudarva AI",
        "status": "healthy",
        "database": "initialized"
    }


# ============================================================
# CUSTOMER TICKET ANALYSIS
# ============================================================

@app.post("/analyze")
def analyze_customer_ticket(ticket: TicketRequest):

    try:

        message = ticket.message.strip()

        if not message:
            raise ValueError(
                "Customer message cannot be empty."
            )

        # Analyse the customer message
        result = analyze_ticket(message)

        # ----------------------------------------------------
        # CASE 1: CLARIFICATION REQUIRED
        # ----------------------------------------------------

        if result.get("clarification_needed", False):

            # Do not save an unresolved ticket as completed.
            return {
                "ticket_id": None,
                "ticket_saved": False,
                **result
            }

        # ----------------------------------------------------
        # CASE 2: ANALYSIS COMPLETED
        # ----------------------------------------------------

        ticket_id = save_ticket(result)

        return {
            "ticket_id": ticket_id,
            "ticket_saved": True,
            **result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Ticket analysis or storage failed."
        )


# ============================================================
# TICKET HISTORY
# ============================================================

@app.get("/tickets")
def list_tickets():

    try:

        tickets = get_all_tickets()

        return {
            "total_tickets": len(tickets),
            "tickets": tickets
        }

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve ticket history."
        )
