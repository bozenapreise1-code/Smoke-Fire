from flask import Flask, render_template
from database import init_db, get_menu_items, seed_menu_if_empty

app = Flask(__name__)

init_db()
seed_menu_if_empty()


@app.route('/')
def home ():
    return render_template('index.html')

@app.route('/menu')
def menu():
    items = get_menu_items()
    return render_template('menu.html', items=items)


if __name__ == "__main__":
    app.run(debug=True)