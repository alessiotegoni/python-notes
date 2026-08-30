# Collezioni di dati non ordinate, non indicizzate, non modificabili e non permettono duplicati

x = { "milano", "roma", "napoli" }
y = set(("venezia", "udine"))

# Non essendo indicizzabili verranno loggati valori casuali non ordinati
for citta in x:
    print(citta)

print("milano" in x)

# Aggiungere elementi

x.add("venezia")

# Rimuovere elementi

# Se il valore non esiste nel set ritorna errore
x.remove("milano")
# Se il valore non esiste nel set NON ritorna errore
x.discard("roma")
# Rimuove un elemento a caso (essendo che gli elementi non sono ordinati)
x.pop()

# del x
# x.clear()

# Extend della list

# Modifica set originale

x.update(y) # rimuove duplicati
x |= { "firenze" } # shortcut update
x.intersection_update(y) # restituisce solo duplicati
x.difference_update(y) # restituisce le differenze di x in confronto a y
x.symmetric_difference_update(y) # restituisce non duplicati

# Non modifica set originale, ne crea uno nuovo
z = x.union(y) # rimuove duplicati
z = x | y # shortcut union
z = x.intersection(y) # restituisce solo duplicati
z = x & y # shortcut intersection
z = x.difference(y) # restituisce le differenze di x in confronto a y
z = z - x # shortcut difference
z = x.symmetric_difference(y) # restituisce solo non duplicati
z = z ^ y # shortcut difference

print(z)
print(x)

# Relationships tra set

a = {30, 40}
b = {30, 40, 50, 60}

# Ritorna true se tutti gli item in a sono inclusi in b
print(a.issubset(b))

# Ritorna true se b contiene tutti gli item in a
print(b.issuperset(a))

# Ritorna true se i due set non hanno nessun item uguale
print(a.isdisjoint(b))
