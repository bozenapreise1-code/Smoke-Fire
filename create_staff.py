from getpass import getpass
from werkzeug.security import generate_password_hash
from database import init_db, add_staff, get_staff

init_db()

username = input("Username: ").strip()
password = getpass("Password: ")

if not username:
    print("Username is required.")
elif len(password) < 8:
    print("Password must be at least 8 characters.")
elif get_staff(username):
    print("This username already exists.")
else:
    add_staff(username, generate_password_hash(password))
    print("Staff account created:", username)