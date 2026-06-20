import mysql.connector
import os

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ.get("MYSQL_ROOT_PASSWORD"),
    database="test_db"
)

print("Connected successfully!")
print("MySQL version:", conn.get_server_info())

conn.close()