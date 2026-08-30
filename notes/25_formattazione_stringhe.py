x = """Come scrivere
una stringa
multiriga"""

peso = 65
altezza = 176
eta = 25

stringa_formattata_nuovo_metodo = f"Ciao sono TS e sono nato il {x}"
print(stringa_formattata_nuovo_metodo)

stringa_formattata_vecchio_metodo = "Ciao sono TS e sono nato il {}"
print(stringa_formattata_vecchio_metodo.format(15))

stringa_formattata_vecchio_metodo = "Ciao sono TS e sono nato il {} del {} {}"
print(stringa_formattata_vecchio_metodo.format(15, 30, "marzo"))

#Formattare stringa in base a indici
stringa_formattata_vecchio_metodo = "Ciao sono TS e sono nato il {1}, peso {0} e altezza {2}"
print(stringa_formattata_vecchio_metodo.format(65, 30, 1.60))

frase = "Ciao sono Luca, ho {eta} anni, peso {peso} e sono alto {altezza}"

print(frase.format(eta=eta, peso=peso, altezza=altezza))

# ==============================================================================
# SPECIFICATORI DI FORMATTAZIONE (Format Specifiers)
# ==============================================================================

num = 10
prezzo = 1250.756
percentuale = 0.7523
numero_grande = 1000000000

# 1. :.2f -> Formatta come float con 2 cifre decimali (arrotonda se necessario)
print(f"Prezzo arrotondato a due decimali: {prezzo:.2f}") # Output: 1250.76

# 2. :.2% -> Moltiplica per 100 e formatta come percentuale con 2 decimali
print(f"Percentuale formattata: {percentuale:.2%}") # Output: 75.23%

# 3. :, o :_ -> Aggiunge il separatore delle migliaia (virgola o underscore)
print(f"Separatore con virgola: {numero_grande:,}")  # Output: 1,000,000,000
print(f"Separatore con underscore: {numero_grande:_}") # Output: 1_000_000_000

# Combinazione: separatore migliaia E decimali insieme
print(f"Prezzo formattato completo: {prezzo:,.2f}") # Output: 1,250.76

# 4. :05d o :06d -> Padding (riempimento) con zeri a sinistra fino alla lunghezza indicata
print(f"Numero con zeri a sinistra: {num:05d}") # Output: 00010

# 5. Spaziature e allineamento (:> destra, :< sinistra, :^ centro) con lunghezza fissa
testo = "Python"
print(f"Allineato a destra (15 caratteri): '{testo:>15}'")
print(f"Allineato al centro (15 caratteri): '{testo:^15}'")

# 6. Conversione in basi numeriche (:b binario, :x esadecimale, :o ottale)
intero = 255
print(f"255 in Binario: {intero:b}")      # Output: 11111111
print(f"255 in Esadecimale: {intero:x}") # Output: ff
