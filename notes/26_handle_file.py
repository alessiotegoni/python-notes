# File handling

# r - Read: apre il file per leggere, errore se non esiste
# a - Append: apre il file per appendere, crea il file se non esiste
# w - Write: apre il file scrivere, crea il file se non esiste
# x - Create: crea il file, errore se esiste

f = open("testo.txt", "r")

# Legge tutto il file
print(f.read())

# Legge i primi 5 caratteri
print(f.read(5))

# Legge la prima riga (piu si richiama e piu scende giu con le righe)
print(f.readline())

for riga in f:
    print(riga)


f = open("testo.txt", "a")
f.write("Ciao mi chiamo ts")

f = open("testo.txt", "w")
f.write("Ciao mi chiamo ts")

# open("testo.txt", "x")

f.close()

import os

# Rimuove file: errore se non lo trova
os.remove("testo.txt")
# Rimuove directory
os.rmdir("prova")
# Check file esistente
os.path.exists("testo.txt")

with open("piu_testo") as f:
    content = f.read()
