import asyncio
from datetime import datetime, timezone
from getpass import getpass
from pymongo.errors import DuplicateKeyError

from app.db.mongodb import connect_to_mongo, close_mongo_connection, get_database
from app.core.security import hash_password
from app.core.config import settings


async def main():
    await connect_to_mongo()
    try:
        email = settings.bootstrap_admin_email.lower()
        existing = await get_database().users.find_one({"email": email})
        if existing:
            print(f"Admin account already exists: {email}")
            return
        password = settings.bootstrap_admin_password or getpass("New admin password (12+ chars): ")
        if len(password) < 12:
            raise SystemExit("Password must contain at least 12 characters.")
        doc = {
            "full_name": "System Administrator",
            "email": email,
            "password_hash": hash_password(password),
            "role": "admin",
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "created_by": "bootstrap",
        }
        try:
            await get_database().users.insert_one(doc)
        except DuplicateKeyError:
            print("Admin already exists.")
            return
        print(f"Admin created: {email}")
    finally:
        await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())
