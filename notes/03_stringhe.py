x = """Come scrivere
una stringa
multiriga"""

print(x[-2])
print(x[:3])  # Prende indice da 0 a 3 (3 escluso)
print(x[3:])  # Prende indice da 3 in poi (3 incluso)
print(x[2:7])  # Prende indice da 2 a 7 (7 non compreso)
print(x[-4:])  # Prende indice da -4 in poi (-4 incluso)
print(x[:-4])  # Prende indice da 0 a -4 (-4 escluso)
# l'end non e' mai incluso in python


x = " lunghezza stringa"
print(len(x))

print(x.strip())  # trim di js, rimuove spazi all'inizio e alla fine
print(x.replace("l", ""))

# In python se non passi niente allo split
# splitta in automatico gli spazi (in js no)
"ciao mondo".split()

# Escape caratteri
stringa_escape = 'Ciao sono TS e sono "un piccolo bambino"'
stringa_escape = "Ciao sono TS e sono alla ricerca dell'amore"


# --- da es_02 ---
# SLICING NEGATIVO: text[:-1] non e' "vuoto", e' "tutto tranne l'ultimo".
#
# Gli indici negativi contano DALLA FINE. Una variabile che puo' diventare
# negativa non va mai usata come indice di slice, perche' python non da'
# errore: cambia silenziosamente significato.

testo = "abcdef"
print(repr(testo[:-1]))   # 'abcde'  <- tutto tranne l'ultimo
print(repr(testo[:0]))    # ''       <- questo si' che e' vuoto

def taglia(testo, max_chars):
    # ❌ L'errore: `max_chars -= 1` con max_chars=0 diventa -1, e testo[:-1]
    #    restituisce 5 caratteri invece di 0. Poi la coda non e' vuota, quindi
    #    ci attacca pure l'ellissi: risultato lungo 3 con un limite di 0.
    #
    # ✅ Il caso base esce per primo, cosi' max_chars - 1 viene usato solo
    #    quando il testo e' davvero piu' lungo del limite.
    if len(testo) <= max_chars:
        return testo
    if max_chars <= 0:
        return ""
    return testo[: max_chars - 1] + "…"

for limite in (0, 1, 3, 10):
    risultato = taglia("abcdef", limite)
    print(f"  taglia('abcdef', {limite}) -> {risultato!r} (len {len(risultato)})")


# --- da es_02 ---
# str.format() interpreta piu' di quanto sembri: oltre a {nome} gestisce {0},
# {a.b}, {x[0]} e i format spec ({n:>10}). Quindi un template che contiene una
# graffa LETTERALE — un json di esempio, un blocco di codice — fa esplodere la
# funzione. Per testo arbitrario, string.Template con la sintassi $name e' piu'
# adatta proprio perche' fa molto meno.


# --- da es_08 ---
# `endswith` accetta una TUPLA: un solo passaggio per piu' alternative.
token = "mondo."
if token.endswith((".", "!", "?")):
    print("  fine frase")


# --- da es_02 ---
# Le regex battono lo split a mano quando il problema e' pattern matching.
import re

template = "Ciao {name}, sei {role}"
print("  segnaposti:", set(re.findall(r"\{(\w+)\}", template)))
# `\w+` esclude da solo il segnaposto vuoto {}, e il carattere di chiusura
# compare una volta sola (con lo split lo cercavo due volte: nel filtro e
# nella proiezione).
