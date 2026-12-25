"""Business rules for orders, bookings, complaints and status."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.models import ComplaintRequest, OrderRequest, ReservationRequest
from app.storage import add_row, next_id, read_rows

TZ = ZoneInfo("Asia/Karachi")

MENU = {
    "S1": ("Chicken corn soup", 450), "S2": ("Vegetable spring rolls", 550),
    "S3": ("Dahi baray", 400), "S4": ("Fish fingers", 950),
    "M1": ("Chicken karahi (half)", 1400), "M2": ("Mutton karahi (half)", 2600),
    "M3": ("Chicken biryani", 550), "M4": ("Daal makhani", 700),
    "M5": ("Grilled chicken", 1250), "M6": ("Beef burger", 900),
    "M7": ("Vegetable Alfredo pasta", 1100), "B1": ("Chicken tikka", 500),
    "B2": ("Seekh kebab", 900), "B3": ("Malai boti", 950),
    "R1": ("Tandoori roti", 40), "R2": ("Garlic naan", 180),
    "D1": ("Gulab jamun", 350), "D2": ("Kheer", 300),
    "D3": ("Chocolate brownie", 500), "K1": ("Mint margarita", 350),
    "K2": ("Lassi", 300), "K3": ("Soft drink", 150), "K4": ("Mineral water", 80),
}
FEES = {"Clifton": 100, "DHA": 150, "Saddar": 200, "PECHS": 250}
TABLES = {1: 2, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 4, 8: 6, 9: 6, 10: 10}


def opening_time(day) -> time:
    return time(14) if day.weekday() == 4 else time(12)  # 4 = Friday


def place_order(req: OrderRequest, confirmed: bool = False) -> str:
    now = datetime.now(TZ)
    if not opening_time(now) <= now.time() <= time(22, 15):
        return "ERROR: Delivery orders are closed right now."
    quantities = {}
    for item in req.items:
        code = item.code.upper()
        if code not in MENU:
            return f"ERROR: {code} is not on the menu."
        quantities[code] = quantities.get(code, 0) + item.quantity
    if max(quantities.values()) > 20:
        return "ERROR: Maximum 20 of one item. Please contact the manager."
    subtotal = sum(MENU[c][1] * q for c, q in quantities.items())
    if subtotal < 800:
        return f"ERROR: Minimum order is Rs 800. Current: Rs {subtotal}."
    total = subtotal + FEES[req.area]
    if not confirmed:
        lines = ", ".join(f"{q} x {MENU[c][0]}" for c, q in quantities.items())
        return (f"NOT SAVED: {lines}; delivery Rs {FEES[req.area]}; "
                f"total Rs {total}; address {req.address}, {req.area}. "
                "There is no Order ID yet, do not mention one. Ask to confirm.")
    order_id = next_id("orders", "ORD")
    add_row("orders", {
        "order_id": order_id, "name": req.name, "email": req.email,
        "address": f"{req.address}, {req.area}",
        "items": ";".join(quantities),
        "quantity": ";".join(str(q) for q in quantities.values()),
        "total": total, "status": "confirmed", "created_at": now.isoformat(),
    })
    return f"OK: Order {order_id} saved. Total Rs {total}."


def free_table(day, start: time, party: int):
    wanted = datetime.combine(day, start)
    busy = set()
    for r in read_rows("reservations"):
        other = datetime.fromisoformat(f"{r['date']}T{r['start_time']}")
        if abs(wanted - other) < timedelta(minutes=90):
            busy.add(int(r["table_no"]))
    for number, seats in sorted(TABLES.items(), key=lambda t: t[1]):
        if seats >= party and number not in busy:
            return number
    return None


def book_table(req: ReservationRequest) -> str:
    now = datetime.now(TZ)
    start = req.start_time.replace(tzinfo=None)
    if not now.date() <= req.date <= now.date() + timedelta(days=30):
        return "ERROR: Bookings are from today up to 30 days ahead."
    if not opening_time(req.date) <= start <= time(21, 30):
        return (f"ERROR: Choose a time from {opening_time(req.date):%H:%M} "
                "to 21:30.")
    if req.date == now.date() and start <= now.time():
        return "ERROR: That time has already passed."
    table = free_table(req.date, start, req.party_size)
    if table is None:
        base = datetime.combine(req.date, start)
        for minutes in (30, -30, 60, -60, 90, -90):
            other = base + timedelta(minutes=minutes)
            t = other.time()
            if (opening_time(req.date) <= t <= time(21, 30)
                    and other > now.replace(tzinfo=None)
                    and free_table(req.date, t, req.party_size)):
                return f"ERROR: No table then. Try {t:%H:%M}."
        return "ERROR: No table near that time. Try another time or day."
    res_id = next_id("reservations", "RES")
    add_row("reservations", {
        "reservation_id": res_id, "name": req.name, "email": req.email,
        "date": req.date.isoformat(), "start_time": f"{start:%H:%M}",
        "party_size": req.party_size, "table_no": table, "status": "confirmed",
    })
    return f"OK: Reservation {res_id}, table {table}."


def record_complaint(req: ComplaintRequest) -> str:
    now = datetime.now(TZ)
    order_id = req.order_id.strip().upper()
    order = next((o for o in read_rows("orders")
                  if o["order_id"] == order_id), None)
    if order is None:
        return "ERROR: Order ID not found."
    if now - datetime.fromisoformat(order["created_at"]) > timedelta(hours=24):
        return "ERROR: Over 24 hours old. Please contact the manager."
    complaint_id = next_id("complaints", "CMP")
    add_row("complaints", {
        "complaint_id": complaint_id, "order_id": order_id,
        "description": req.description, "status": "open",
        "created_at": now.isoformat(),
    })
    return f"OK: Complaint {complaint_id} recorded."


def order_status(order_id: str, email: str) -> str:
    """Return the status only when the Order ID and email both match."""
    for o in read_rows("orders"):
        if (o["order_id"] == order_id.strip().upper()
                and o["email"].lower() == email.strip().lower()):
            return (f"OK: Order {o['order_id']} is {o['status']}. "
                    f"Total Rs {o['total']}.")
    return "ERROR: No order found for that Order ID and email."
