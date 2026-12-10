
from getpass import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password


def create_or_reset_recruiter():
    db = SessionLocal()

    try:
        print("\n=== Create / Reset Recruiter Account ===")

        full_name = input("Enter full name: ").strip()
        email = input("Enter email: ").strip().lower()

        if not full_name or not email:
            print("Name and email are required.")
            return

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user and existing_user.role != "RECRUITER":
            print("This email belongs to a non-recruiter account.")
            print("No changes were made.")
            return

        password = getpass("Enter new password (minimum 8 characters): ")
        confirm_password = getpass("Confirm new password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if existing_user:
            existing_user.full_name = full_name
            existing_user.password_hash = hash_password(password)
            existing_user.is_active = True

            message = "Recruiter account updated successfully!"

        else:
            recruiter = User(
                full_name=full_name,
                email=email,
                password_hash=hash_password(password),
                role="RECRUITER",
                is_active=True,
            )

            db.add(recruiter)
            message = "Recruiter account created successfully!"

        db.commit()

        print(f"\n{message}")
        print(f"Name: {full_name}")
        print(f"Email: {email}")
        print("Role: RECRUITER")
        print("Account: Active")

    except Exception as error:
        db.rollback()
        print(f"Error: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    create_or_reset_recruiter()
