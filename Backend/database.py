import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="VG@1492006@",
        database="cyber_master"
    )

    return connection
if __name__ == "__main__":
      connection = get_connection()
      print("Database Connected Successfully!")
      connection.close()