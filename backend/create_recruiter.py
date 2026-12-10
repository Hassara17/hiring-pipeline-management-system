
from getpass import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password


def create_recruiter():
    db = SessionLocal()

    try:
        print("\n=== Create Recruiter Account ===")

        full_name = input("Enter full name: ").strip()
        email = input("Enter email: ").strip().lower()

        if not full_name or not email:
            print("Name and email are required.")
            return

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("An account with this email already exists.")
            return

        password = getpass("Enter password (minimum 8 characters): ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        recruiter = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="RECRUITER",
            is_active=True,
        )

        db.add(recruiter)
        db.commit()
        db.refresh(recruiter)

        print("\nRecruiter account created successfully!")
        print(f"User ID: {recruiter.id}")
        print(f"Name: {recruiter.full_name}")
        print(f"Email: {recruiter.email}")
        print(f"Role: {recruiter.role}")

    except Exception as error:
        db.rollback()
        print(f"Error creating recruiter: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    create_recruiter()
