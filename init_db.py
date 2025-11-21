from models.database import Database
import config

print("Initializing Database connection...")
db = Database()

if not db.use_mock:
    print("Verifying sheets...")
    # This triggers initialize_sheets() in connect()
    print("Database initialization complete.")
else:
    print("Database is in Mock mode (check logs for why).")

