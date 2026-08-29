import os

import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("CYBER_DB_HOST", "localhost"),
        user=os.getenv("CYBER_DB_USER", "root"),
        password=os.getenv("CYBER_DB_PASSWORD", ""),
        database=os.getenv("CYBER_DB_NAME", "cyber_master"),
    )

    return connection
if __name__ == "__main__":
      connection = get_connection()
      print("Database Connected Successfully!")
      connection.close()