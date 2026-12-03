from unicodedata import category

from flask import Flask, render_template, request, redirect, url_for
from database import init_db, get_menu_items, seed_menu_if_empty, add_reservation

app = Flask(__name__)

init_db()
seed_menu_if_empty()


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
        else:
            add_reservation(name, phone, date, time, int(guests))
            return redirect(url_for('reserve', success=1))
    return render_template('reserve.html', error=error, success=success)


if __name__ == "__main__":
    app.run(debug=True)