# Collezioni di dati ordinate, indicizzate, non modificabili e permettono duplicati

tuple_constr = tuple(("milano", "roma"))

# Output: (P, y, t, h, o, n)
str_tuple = tuple("Python")

# Se la tupla ha un solo elemento quella tupla
# non sara gestita come tale ma diventera il
# type dell'elemento al proprio interno.

x = ("milano")
print(type(x)) # str

# Se si vuole che il type non sia quello
# al proprio interno allora bisogna aggiungere
# una virgola dopo il valore.
# Questo perche cio che definisce la tupla
# non sono le parentesi ma la ,

y = ("milano",)
# E' la stessa cosa di scrivere
y = "milano",

print(type(y)) # tuple

# Verificare se valore e' dentro la tupla
if "milano" in y:
    print("ok")

# Essendo la tupla non modificabile in nessun modo
# per modificarla dovremmo convertirla in list
# modificare la list e riconvertirla di nuovo
x = ("milano", "roma", "napoli")
y = list(x)
y[0] = "venezia"
x = tuple(y)
print(x)

# del x

# Spacchettamento tuple (destructuring js),
# funziona come js ma ... e' * (rest operator in js)
# in Python devi spacchettare obbligatoriamente tutti gli elementi (o usare *)
# e lo spacchettamento si puo fare anche non perforza come ultima operazione

v, r, *citta_restanti = x
v, *citta_restanti, n = x
print(v, citta_restanti, n)

# Concatenazione tuple
altre_citta = x + tuple(citta_restanti)
print(altre_citta)

# Ritorna il conteggio di quante volte
# quel valore si ripete all'interno della tupla
print(altre_citta.count("napoli"))

# Ritorna il primo indice dell'elemento dentro la tuple
print(altre_citta.index("napoli"))
