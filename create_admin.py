import sys
import getpass
from werkzeug.security import generate_password_hash
from database import ensure_db_initialized, query_db, modify_db

def create_admin():
    ensure_db_initialized()
    print("=== CivicConnect First Administrator Setup ===")
    if len(sys.argv) >= 5:
        name = sys.argv[1].strip()
        email = sys.argv[2].strip().lower()
        phone = sys.argv[3].strip()
        password = sys.argv[4].strip()
    else:
        name = input("Enter Admin Full Name: ").strip()
        email = input("Enter Admin Email: ").strip().lower()
        phone = input("Enter Admin Phone Number: ").strip()
        password = getpass.getpass("Enter Admin Password: ").strip()
        confirm_password = getpass.getpass("Confirm Admin Password: ").strip()
        if password != confirm_password:
            print("Error: Passwords do not match.")
            sys.exit(1)

    if not name or not email or not phone or not password:
        print("Error: All fields are required.")
        sys.exit(1)

    existing = query_db("SELECT id FROM users WHERE email = %s", (email,), one=True)
    if existing:
        print(f"Error: A user with email '{email}' already exists.")
        sys.exit(1)

    hashed_pw = generate_password_hash(password)
    modify_db(
        "INSERT INTO users (name, email, phone, password, role) VALUES (%s, %s, %s, %s, %s)",
        (name, email, phone, hashed_pw, 'admin')
    )
    print(f"Success: Administrator '{name}' ({email}) registered successfully.")

if __name__ == '__main__':
    create_admin()
