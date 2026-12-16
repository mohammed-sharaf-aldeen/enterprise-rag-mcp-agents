import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

from .config import DATA_DIR
from .retriever import Retriever

mcp = FastMCP("Nakheel Logistics Assistant")


class PolicySearchInput(BaseModel):
    query: str = Field(min_length=2)
    top_k: int = Field(default=3, ge=1, le=10)


class LeaveBalanceInput(BaseModel):
    employee_id: str = Field(min_length=2)


class TicketInput(BaseModel):
    employee_id: str = Field(min_length=2)
    category: str = Field(min_length=2)
    description: str = Field(min_length=5)


def search_policies(query: str, top_k: int = 3) -> dict:
    try:
        params = PolicySearchInput(query=query, top_k=top_k)
    except Exception as exc:
        return {"error": str(exc), "results": []}
    return {
        "results": [
            {"text": item.text, "source": item.source, "chunk": item.chunk}
            for item in Retriever().search(params.query, params.top_k)
        ]
    }


def get_leave_balance(employee_id: str) -> dict:
    try:
        params = LeaveBalanceInput(employee_id=employee_id)
    except Exception as exc:
        return {"error": str(exc)}

    employee_id = params.employee_id.strip().upper()
    employees_path = DATA_DIR / "employees.json"
    with employees_path.open("r", encoding="utf-8") as handle:
        employees = json.load(handle)
    for employee in employees:
        if employee["employee_id"].upper() == employee_id:
            return {
                "employee_id": employee_id,
                "leave_balance_days": employee["leave_balance_days"],
            }
    return {"error": f"Employee {employee_id} was not found"}


def create_it_ticket(
    employee_id: str,
    category: str,
    description: str,
    tickets_path: Path = None,
) -> dict:
    try:
        params = TicketInput(
            employee_id=employee_id,
            category=category,
            description=description,
        )
    except Exception as exc:
        return {"error": str(exc)}

    tickets_path = tickets_path or DATA_DIR / "tickets.json"
    tickets = []
    if tickets_path.exists():
        with tickets_path.open("r", encoding="utf-8") as handle:
            tickets = json.load(handle)

    next_number = len(tickets) + 1
    ticket_id = f"IT-{next_number:04d}"
    ticket = {
        "ticket_id": ticket_id,
        "employee_id": params.employee_id.strip().upper(),
        "category": params.category.strip(),
        "description": params.description.strip(),
    }
    tickets.append(ticket)
    tickets_path.parent.mkdir(parents=True, exist_ok=True)
    with tickets_path.open("w", encoding="utf-8") as handle:
        json.dump(tickets, handle, indent=2)
    return {"ticket": ticket}


def list_my_tickets(employee_id: str, tickets_path: Path = None) -> dict:
    try:
        params = LeaveBalanceInput(employee_id=employee_id)
    except Exception as exc:
        return {"error": str(exc)}

    tickets_path = tickets_path or DATA_DIR / "tickets.json"
    if not tickets_path.exists():
        return {"tickets": []}
    with tickets_path.open("r", encoding="utf-8") as handle:
        tickets = json.load(handle)
    employee_id = params.employee_id.strip().upper()
    return {
        "tickets": [
            ticket for ticket in tickets
            if ticket["employee_id"].upper() == employee_id
        ]
    }


mcp.tool()(search_policies)
mcp.tool()(get_leave_balance)
mcp.tool()(create_it_ticket)
mcp.tool()(list_my_tickets)


if __name__ == "__main__":
    mcp.run(transport="stdio")
