
import mysql.connector

# Create connection object
conn = mysql.connector.connect(
    host="localhost",
    user="USER",
    password="CHANGE_ME",  # set your own MySQL password
    database="MYDB"
)

# Create cursor object
cursor = conn.cursor()

# Example: Execute a query
cursor.execute("SELECT * FROM TBLUSER")

# Fetch and print results
for row in cursor.fetchall():
    print(row)

# Close connections
cursor.close()
conn.close()

print ("done")
