"""CSV reading, writing and record IDs."""
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

HEADERS = {
    "orders": ["order_id", "name", "email", "address", "items",
               "quantity", "total", "status", "created_at"],
    "reservations": ["reservation_id", "name", "email", "date",
                     "start_time", "party_size", "table_no", "status"],
    "complaints": ["complaint_id", "order_id", "description",
                   "status", "created_at"],
}


def read_rows(table: str) -> list[dict]:
    path = DATA_DIR / f"{table}.csv"
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def add_row(table: str, row: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / f"{table}.csv"
    is_new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS[table])
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def next_id(table: str, prefix: str) -> str:
    return f"{prefix}-{len(read_rows(table)) + 1:04d}"
