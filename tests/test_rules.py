"""Automatic tests for the business rules. Run: python -m pytest -v"""
from datetime import date, datetime, time

import pytest

from app import storage, tools
from app.models import ComplaintRequest, OrderRequest, ReservationRequest


class FixedTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 12, 24, 14, 0, tzinfo=tz)  # Thursday 2 pm


@pytest.fixture(autouse=True)
def safe_data(tmp_path, monkeypatch):
    """Use a temporary folder and a fixed clock, so real CSV files stay safe."""
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(tools, "datetime", FixedTime)


def order(quantity=2):
    return OrderRequest(name="Ali", email="ali@example.com", address="House 12",
                        area="DHA", items=[{"code": "M3", "quantity": quantity}])


def booking(day, hour, party):
    return ReservationRequest(name="Sara", email="sara@example.com",
                              date=date(2026, 12, day), start_time=time(hour),
                              party_size=party)


def test_total_shown_but_not_saved():
    assert "total Rs 1250" in tools.place_order(order())
    assert storage.read_rows("orders") == []


def test_confirmed_order_is_saved():
    assert "ORD-0001" in tools.place_order(order(), confirmed=True)


def test_minimum_order():
    assert "Minimum order" in tools.place_order(order(quantity=1))


def test_double_booking_is_refused():
    assert "table 10" in tools.book_table(booking(24, 21, 10))
    assert "Try 19:30" in tools.book_table(booking(24, 21, 10))


def test_friday_1pm_is_closed():
    assert "ERROR" in tools.book_table(booking(25, 13, 2))


def test_wrong_order_id_complaint():
    req = ComplaintRequest(order_id="ORD-9999", description="Cold food")
    assert "not found" in tools.record_complaint(req)


def test_order_status_needs_matching_email():
    tools.place_order(order(), confirmed=True)
    assert "confirmed" in tools.order_status("ORD-0001", "ali@example.com")
    assert "ERROR" in tools.order_status("ORD-0001", "other@example.com")
