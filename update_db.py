
from sqlalchemy import inspect, text
from app.database import engine

# Check existing Employee table columns
inspector = inspect(engine)

columns = [
    column["name"]
    for column in inspector.get_columns("employees")
]

# Add image column only if it doesn't already exist
if "image" not in columns:

    with engine.begin() as connection:
        connection.execute(
            text("ALTER TABLE employees ADD COLUMN image VARCHAR(255)")
        )

    print("Image column added successfully!")

else:
    print("Image column already exists!")
