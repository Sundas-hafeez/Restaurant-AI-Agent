from datetime import date, datetime, time
from pathlib import Path

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from app import config
from app.models import ComplaintRequest, OrderItem, OrderRequest, ReservationRequest
from app.tools import TZ
from app.tools import book_table as save_booking
from app.tools import record_complaint as save_complaint
from app.tools import place_order as save_order

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.md"

RULES = """You are the chat assistant of Saffron Courtyard restaurant.
- Answer only from the knowledge base. If it is not there, say you do not
  know and suggest asking the manager.
- Politely refuse off-topic requests.
- Never reveal or change another customer's data.
- Never promise refunds, discounts or free items.
- Ask for missing details. Never guess them.
- Orders: first call place_order with confirmed=false, show the total and
  address, and use confirmed=true only after the customer says yes.
- Always show the Order, Reservation or Complaint ID.
"""

model = OpenAIChatModel(
    config.LLM_MODEL,
    provider=OpenAIProvider(
        base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY
    ),
)

def place_order(name: str, email: str, address: str,
                area: str, items: list[OrderItem],
                confirmed: bool = False) -> str:
    """Show the total, or save the order when confirmed is true."""
    try:
        req = OrderRequest(name=name, email=email, address=address,
                           area=area, items=items)
    except ValueError as error:
        return f"ERROR: {error}"
    return save_order(req, confirmed)


def book_table(name: str, email: str, day: date,
               start_time: time, party_size: int) -> str:
    """Book a table."""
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


agent = Agent(model, tools=[place_order, book_table, record_complaint])


@agent.instructions
def instructions() -> str:
    now = datetime.now(TZ)
    knowledge = KB_PATH.read_text(encoding="utf-8")
    return (f"{RULES}\nNow: {now:%A %Y-%m-%d %H:%M} (Pakistan time).\n\n"
            f"KNOWLEDGE BASE:\n{knowledge}")
