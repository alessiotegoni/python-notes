from conn import cursor, db

sql = "UPDATE clienti SET nome = %s WHERE nome LIKE %s"
cursor.execute(sql, ("Luchino", "Luca"))

db.commit()

print(f"Numero di righe aggiornate: {cursor.rowcount}")
