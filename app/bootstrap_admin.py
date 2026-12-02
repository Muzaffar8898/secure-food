
from getpass import getpass

from app.database import SessionLocal
from app.models import User
from app.security import hash_password

def main():
    email = input("Administrator email: ").strip().lower()
    password = getpass("Administrator password: ")

    if len(password) < 16:
        raise SystemExit("Use at least 16 characters.")

    db = SessionLocal()

    try:
        if db.query(User).filter(User.email == email).first():
            raise SystemExit("Account already exists.")

        admin = User(
            email=email,
            password_hash=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Administrator provisioned successfully.")

    finally:
        db.close()

if __name__ == "__main__":
    main()
