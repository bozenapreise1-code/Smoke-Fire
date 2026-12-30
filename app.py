import os
import secrets
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, render_template, request, redirect, url_for, session
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash
from database import init_db, get_menu_items, seed_menu_if_empty, add_reservation, is_fully_booked, get_staff, get_reservations, cancel_reservation

app = Flask(__name__)

app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

csrf = CSRFProtect(app)

init_db()
seed_menu_if_empty()

def is_in_future(date, time):
    try:
        booking = datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")
    except ValueError:
        return False
    now = datetime.now(ZoneInfo("Europe/Riga")).replace(tzinfo=None)
    return booking > now

@app.route('/')
def home ():
    return render_template('index.html')

@app.route('/menu')
def menu():
    category = request.args.get('category')
    items = get_menu_items(category)
    return render_template('menu.html', items=items, category=category)

@app.route('/reserve', methods=['GET','POST'])
def reserve():
    error = None
    success = request.args.get('success') == '1'

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        date = request.form.get('date', '').strip()
        time = request.form.get('time', '').strip()
        guests = request.form.get('guests', '').strip()

        if not name or not phone or not date or not time or not guests.isdigit():
            error = "Lūdzu, aizpildi visus laukus."
        elif not 1 <= int(guests) <= 12:
            error = "Viesu skaitam jābūt no 1 līdz 12."
        elif not is_in_future(date, time):
            error = "Lūdzu izvēlies datumu un laiku nākotnē."
        elif is_fully_booked(date, time):
            error = "Šajā laikā visi galdiņi ir aizņemti. Lūdzu, izvēlies citu laiku."
        else:
            add_reservation(name, phone, date, time, int(guests))
            return redirect(url_for('reserve', success=1))
    return render_template('reserve.html', error=error, success=success)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        staff = get_staff(username)

        if staff and check_password_hash(staff['password_hash'], password):
            session['staff_id'] = staff['id']
            session['staff_username'] = staff['username']
            return redirect(url_for('staff_page'))

        error = "Nepareizs lietotājvārds vai parole."

    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/staff')
def staff_page():
    if 'staff_id' not in session:
        return redirect(url_for('login'))

    today = datetime.now(ZoneInfo('Europe/Riga')).strftime("%Y-%m-%d")
    reservations = get_reservations(today)

    return render_template('staff.html', username=session['staff_username'], reservations=reservations)

@app.route('/staff/cancel/<int:reservation_id>', methods=['POST'])
def cancel(reservation_id):
    if 'staff_id' not in session:
        return redirect(url_for('login'))

    cancel_reservation(reservation_id)
    return redirect(url_for('staff_page'))

if __name__ == "__main__":
     app.run(debug=True)