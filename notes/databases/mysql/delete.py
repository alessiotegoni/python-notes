from conn import cursor, db

sql = "DELETE FROM clienti WHERE nome = %s AND cognome = %s"
cursor.execute(sql, ("Anna", "Rossi"))

db.commit()

print(f"Numero di righe cancellate: {cursor.rowcount}")
