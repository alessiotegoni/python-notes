from conn import conn, cursor

sql = "INSERT INTO Seat (seat_id, taken, price) VALUES (?, ?, ?)"

cursor.execute(
    sql,
    ("C1", 2, 300.21),
)

conn.commit()
