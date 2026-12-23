import re
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from app import config
from app.models import ComplaintRequest, OrderRequest, ReservationRequest
from app.tools import TZ
from app.tools import book_table as save_booking
from app.tools import place_order as save_order
from app.tools import record_complaint as save_complaint

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.md"

RULES = """You are the chat assistant of Saffron Courtyard restaurant.
- Answer only from the knowledge base. If it is not there, say you do not
  know and suggest asking the manager.
- Politely refuse off-topic requests.
- Never reveal or change another customer's data.
- Orders are for immediate delivery only. Never offer to schedule one.
- Never promise refunds, discounts or free items.
- Ask for missing details. Never guess them.
- Orders: first call place_order with confirmed=false, show the total and
  address, and use confirmed=true only after the customer says yes.
- Never write an Order, Reservation or Complaint ID unless a tool returned it.
- Always call the tool to check a booking. Never decide availability
  yourself. Suggest only the times the tool returns, never your own.
"""


class Item(BaseModel):
    code: str
    quantity: int


PENDING = set()


def place_order(ctx: RunContext, name: str, email: str, address: str, area: str,
                items: list[Item], confirmed: bool = False) -> str:
    """Show the total, or save the order when confirmed is true.
    items use menu codes such as M3."""
    try:
        req = OrderRequest(name=name, email=email, address=address, area=area,
                           items=[i.model_dump() for i in items])
    except ValueError as error:
        return f"ERROR: {error}"
    key = (email.lower(), area,
           tuple(sorted((i.code.upper(), i.quantity) for i in items)))
    said = str(ctx.prompt).strip().lower()
    if confirmed and (key not in PENDING or not re.match(
            r"(yes|confirm|ok|ji|haan)\b", said)):
        return "ERROR: Not saved. Use confirmed=false, then wait for yes."
    result = save_order(req, confirmed)
    if result.startswith("NOT SAVED"):
        PENDING.add(key)
    elif result.startswith("OK"):
        PENDING.discard(key)
    return result


def book_table(name: str, email: str, day: str,
               start_time: str, party_size: int) -> str:
    """Book a table. day is YYYY-MM-DD, start_time is HH:MM (24-hour)."""
    try:
        req = ReservationRequest(name=name, email=email, date=day,
                                 start_time=start_time,
                                 party_size=party_size)
    except ValueError as error:
        return f"ERROR: {error}"
    return save_booking(req)


def record_complaint(order_id: str, description: str) -> str:
    """Record a complaint about an existing order."""
    try:
        req = ComplaintRequest(order_id=order_id, description=description)
    except ValueError as error:
        return f"ERROR: {error}"
    return save_complaint(req)


model = OpenAIChatModel(
    config.LLM_MODEL,
    provider=OpenAIProvider(
        base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY
    ),
)

agent = Agent(model, tools=[place_order, book_table, record_complaint])


@agent.instructions
def instructions() -> str:
    now = datetime.now(TZ)
    knowledge = KB_PATH.read_text(encoding="utf-8")
    return (f"{RULES}\nNow: {now:%A %Y-%m-%d %H:%M} (Pakistan time).\n\n"
            f"KNOWLEDGE BASE:\n{knowledge}")
