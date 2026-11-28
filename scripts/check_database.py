import os

# from dotenv import load_dotenv
from github_ingestion.load import get_connection

# # Load environment variables from .env
# load_dotenv()

# Connect to PostgreSQL
# with psycopg.connect(
#     host=os.getenv("POSTGRES_HOST"),
#     port=os.getenv("POSTGRES_PORT"),
#     dbname=os.getenv("POSTGRES_DB"),
#     user=os.getenv("POSTGRES_USER"),
#     password=os.getenv("POSTGRES_PASSWORD")
# ) as connection:
#     print("Successfully connected to PostgreSQL!")

    # Check which database and user we connected with
with get_connection() as connection:
    print("Successfully connected to PostgreSQL!")

    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user")
        result = cursor.fetchone()

        if result is None:
            raise RuntimeError("Database query returned no result")

        print(f"Database: {result[0]}")
        print(f"User: {result[1]}")