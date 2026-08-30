import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="em_pysql_course"
)

cursor = db.cursor()
# cursor.execute("CREATE DATABASE em_pysql_course")
# cursor.execute("SHOW DATABASES")
# for database in cursor:
#     print(database)

# cursor.execute("CREATE TABLE IF NOT EXISTS clienti (id INT AUTO_INCREMENT PRIMARY KEY, nome VARCHAR (255))")
# cursor.execute("ALTER TABLE clienti ADD COLUMN cognome VARCHAR (255) NOT NULL")

# Ottenere i risultati della query
# cursor.fetchall()
