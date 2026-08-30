from conn import cursor, db

sql = "INSERT INTO clienti (nome, cognome) VALUES (%s, %s);"

# Inserire solo una riga
values = ("Luca", "Rossi")
cursor.execute(sql, values)

# Inserire piu righe
many_values = [
    ("Anna", "Neri"),
    (None, "Ciano"),
    ("Giovanni", "Viola"),
]
cursor.executemany(sql, many_values)


# Va chiamato per applicare delle modifiche fatte (insert, update, delete)
db.commit()

# Prendere ultimo id di riga inserita (solo se inserita una riga singola)
print(f"id riga inserita {cursor.lastrowid}")
