# Smoke & Fire

A demo website for a fictional grill bar in Riga. Visitors can browse the menu by category and book a table online. Built as a full-stack Flask project to practise backend development. The site content is in Latvian.

**Live demo:** https://smoke-fire.onrender.com

> Hosted on a free tier: the first load can take up to a minute, and saved data may be reset at any time.


## Features

- Landing page with about, menu categories, gallery, events and contact sections
- Menu page loaded from a SQLite database, filterable by category (Grill, Food, Drinks)
- Reservation form (name, phone, date, time, guests) saved to the database
- Server-side validation: required fields and 1-12 guests
- Redirect after a successful submission, so refreshing the page does not create duplicate reservations
- Menu is filled with sample dishes automatically when the database is empty
- Responsive layout with a mobile navigation menu
- SQL queries use parameter placeholders instead of string formatting

## Tech Stack

- Python 3, Flask, Jinja2 templates
- SQLite (via the built-in `sqlite3` module)
- HTML, CSS, a little JavaScript (mobile menu)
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

Open http://127.0.0.1:5000 in your browser. The database file (`database.db`) is created automatically on the first run.

## Routes

| Route | Description |
|---|---|
| `/` | Landing page |
| `/menu` | Full menu; `/menu?category=...` filters by category |
| `/reserve` | Reservation form (GET shows the form, POST saves it) |

## Project Structure

```
app.py          # Flask routes and validation
database.py     # Database connection, table creation, queries
templates/      # HTML pages (index, menu, reserve)
static/         # CSS, JavaScript, images
```

## Known Limitations / Roadmap

- No admin page: saved reservations can only be viewed in the database
- No email confirmation or notification for new reservations
- No CSRF protection or spam protection on the reservation form
- Reservation dates are not checked (past dates and double bookings are allowed)
- On Render's free tier the SQLite file is not persistent, so data can be lost after a restart. Planned: migrate to PostgreSQL
- Menu items can only be added in code, not through an interface