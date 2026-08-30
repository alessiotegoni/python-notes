from conn import cursor, db

sql = "SELECT \
    cl.nome, cl.cognome, ci.nome_citta \
    FROM clienti cl \
    LEFT JOIN citta ci \
    ON cl.citta = ci.id"
    
cursor.execute(sql)

print(cursor.fetchall())
