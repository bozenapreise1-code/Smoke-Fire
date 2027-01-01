import os

# Tests must never touch the live database, so remove its address first.
os.environ.pop("DATABASE_URL", None)

from datetime import date, timedelta

import pytest
from werkzeug.security import generate_password_hash

import database
from app import app

TOMORROW = (date.today() + timedelta(days=1)).isoformat()
IN_TWO_DAYS = (date.today() + timedelta(days=2)).isoformat()


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Every test gets its own empty database in a temporary folder.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(app.config, "WTF_CSRF_ENABLED", False)
    database.init_db()
    database.add_staff("anna", generate_password_hash("test-password"))
    return app.test_client()


def book(client, day=TOMORROW, time="19:00", guests="2"):
    return client.post("/reserve", data={
        "name": "Test Guest",
        "phone": "20000000",
        "date": day,
        "time": time,
        "guests": guests,
    })


def log_in(client, password="test-password"):
    return client.post("/login", data={"username": "anna", "password": password})


def saved_reservations():
    return database.get_reservations("2000-01-01")


# Pages

@pytest.mark.parametrize("page", ["/", "/menu", "/reserve", "/login"])
def test_public_pages_open(client, page):
    assert client.get(page).status_code == 200


# Reservations

def test_reservation_is_saved(client):
    response = book(client)

    assert response.status_code == 302
    assert len(saved_reservations()) == 1
    assert saved_reservations()[0]["status"] == "new"


def test_past_date_is_refused(client):
    book(client, day="2020-01-01")

    assert len(saved_reservations()) == 0


@pytest.mark.parametrize("guests", ["0", "13", "abc", ""])
def test_wrong_guest_count_is_refused(client, guests):
    book(client, guests=guests)

    assert len(saved_reservations()) == 0


def test_sixth_booking_is_refused(client):
    for _ in range(5):
        book(client)

    response = book(client)

    assert "aizņemti" in response.text
    assert len(saved_reservations()) == 5


def test_tables_are_taken_for_two_hours(client):
    for _ in range(5):
        book(client, time="19:00")

    book(client, time="20:59")
    assert len(saved_reservations()) == 5

    book(client, time="21:00")
    assert len(saved_reservations()) == 6


def test_other_day_is_still_free(client):
    for _ in range(5):
        book(client)

    book(client, day=IN_TWO_DAYS)

    assert len(saved_reservations()) == 6


# Staff login

def test_staff_page_needs_login(client):
    response = client.get("/staff")

    assert response.status_code == 302
    assert response.location == "/login"


def test_wrong_password_is_refused(client):
    response = log_in(client, password="wrong-password")

    assert "Nepareizs" in response.text
    assert client.get("/staff").status_code == 302


def test_staff_can_see_reservations(client):
    book(client)
    log_in(client)

    response = client.get("/staff")

    assert response.status_code == 200
    assert "Test Guest" in response.text


def test_logout(client):
    log_in(client)
    client.get("/logout")

    assert client.get("/staff").status_code == 302


# Cancelling

def test_staff_can_cancel(client):
    book(client)
    log_in(client)

    client.post(f"/staff/cancel/{saved_reservations()[0]['id']}")

    assert saved_reservations()[0]["status"] == "cancelled"


def test_visitor_cannot_cancel(client):
    book(client)

    client.post(f"/staff/cancel/{saved_reservations()[0]['id']}")

    assert saved_reservations()[0]["status"] == "new"


def test_cancelling_frees_a_table(client):
    for _ in range(5):
        book(client)
    log_in(client)
    client.post(f"/staff/cancel/{saved_reservations()[0]['id']}")

    assert book(client).status_code == 302


# Security

def test_form_without_csrf_token_is_refused(client, monkeypatch):
    monkeypatch.setitem(app.config, "WTF_CSRF_ENABLED", True)

    assert book(client).status_code == 400
    assert len(saved_reservations()) == 0
