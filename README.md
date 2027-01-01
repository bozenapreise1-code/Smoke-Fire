# Smoke & Fire

A demo website for a fictional grill bar in Riga. Visitors can browse the menu and book a table online, and staff can log in to see and cancel reservations. Built as a full-stack Flask project to practise backend development. The site content is in Latvian.

**Live demo:** https://smoke-fire.onrender.com

> Hosted on a free tier, so the first load can take up to a minute. This is a demo: please do not enter real personal data.

## Features

**For visitors**

- Landing page with about, menu categories, gallery, events and contact sections
- Menu page loaded from the database, filterable by category (Grill, Food, Drinks)
- Reservation form with server-side validation: required fields, 1-12 guests, future dates only
- No overbooking: the restaurant has 5 tables and each reservation holds one for 2 hours
- Responsive layout with a mobile navigation menu

**For staff**

- Login and logout
- List of today's and upcoming reservations
- Cancelling a reservation, with a confirmation pop-up; the table becomes free again

**Security**

- Passwords are stored as hashes, never as plain text
- CSRF protection on all forms
- SQL queries use parameter placeholders instead of string formatting
- The secret key and database address are kept in environment variables, not in the code

## Tech Stack

- Python 3, Flask, Jinja2, Flask-WTF (CSRF protection)
- PostgreSQL (Neon) on the live site, SQLite for local development
- HTML, CSS, a little JavaScript
- pytest
- Gunicorn, deployed on Render

## How to Run Locally

```bash
git clone https://github.com/bozenapreise1-code/Smoke-Fire.git
cd Smoke-Fire
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. The local database file (`database.db`) is created automatically on the first run.

To use the staff page, create a staff account and log in at `/login`:

```bash
python create_staff.py
```

## Environment Variables

Both are optional for local development.

| Variable | Description |
|---|---|
| `SECRET_KEY` | Signs login sessions. Without it, a random key is used and logins end when the app restarts |
| `DATABASE_URL` | PostgreSQL address. Without it, the app uses the local SQLite file |

## Tests

```bash
pip install pytest
python -m pytest
```

The tests cover reservations, double bookings, staff login, cancelling and CSRF protection. They use a temporary database, so no real data is changed.

## Routes

| Route | Description |
|---|---|
| `/` | Landing page |
| `/menu` | Full menu; `/menu?category=...` filters by category |
| `/reserve` | Reservation form (GET shows the form, POST saves it) |
| `/login`, `/logout` | Staff login and logout |
| `/staff` | Upcoming reservations (staff only) |
| `/staff/cancel/<id>` | Cancels a reservation (POST, staff only) |

## Project Structure

```
app.py            # Flask routes and validation
database.py       # Database connection, table creation, queries
create_staff.py   # Creates a staff account from the terminal
test_app.py       # Automated tests
templates/        # HTML pages
static/           # CSS, JavaScript, images
```

## Known Limitations / Roadmap

- No email confirmation or notification for new reservations
- No limit on login attempts and no spam protection on the reservation form
- Menu items can only be added in code, not through an interface
