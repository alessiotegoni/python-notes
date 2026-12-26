from conn import conn, cursor

sql = "UPDATE Seat SET price = ? WHERE taken >= ?"
cursor.execute(sql, (350, 2))

conn.commit()

print(f"Numero di righe aggiornate: {cursor.rowcount}")
