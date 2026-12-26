from conn import cursor

sql = "SELECT * from Seat"
cursor.execute(sql)

print(cursor.fetchall())
