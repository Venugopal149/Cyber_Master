import os
import mysql.connector
from dotenv import load_dotenv

# Load variables from .env
from pathlib import Path
load_dotenv(Path(__file__).resolve().parent / ".env")


def get_connection():
    connection = mysql.connector.connect(
        connection_timeout=5,
        host=os.getenv("CYBER_DB_HOST", "localhost"),
        user=os.getenv("CYBER_DB_USER", "root"),
        password=os.getenv("CYBER_DB_PASSWORD", ""),
        database=os.getenv("CYBER_DB_NAME", "cyber_master")
    )

    return connection


if __name__ == "__main__":
    connection = get_connection()
    print("Database Connected Successfully!")
    connection.close()