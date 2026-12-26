from conn import cursor

sql = "SELECT * FROM clienti WHERE nome IS NOT NULL"
cursor.execute(sql)

# Prendere tutte le righe (ritorna una list di tuple)
# result = cursor.fetchall()

# Prende una sola riga (non ritorna una list ma direttamente la tupla)
result = cursor.fetchone()

for row in result:
    print(row)
