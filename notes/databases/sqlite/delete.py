from conn import conn, cursor

sql = "DELETE FROM Seat WHERE taken = ?"
cursor.execute(sql, (0,))

conn.commit()

print(f"Numero di righe cancellate: {cursor.rowcount}")
