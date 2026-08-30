x = 11

if x == 5:
    print(f"{x} uguale a 10")
elif x < 10: # elif come else if su js
    print(f"{x} minore a 10")
else:
    print(f"{x} diverso da 10")

if 10 < x < 20:
    print("Compreso tra 10 e 20")

if x >= 10 and x <= 20:
    print("Compreso tra 10 e 20")

if not(x < 10):
    print(f"{x} non e' minore di 10")

# short hand
if x > 10: print("maggiore")
elif x < 12: print("minore")

print("e' maggiore di 10") if x > 10 else print("e' minore di 10")


# --- da es_04 ---
# CONFRONTI CONCATENATI: i segni devono puntare tutti nella stessa direzione.

temperatura = -1

# ❌ SEMBRA "fuori dall'intervallo 0..2" e invece NON LO E'.
# `0 < t > 2` si espande in `(0 < t) and (t > 2)`, cioe' "maggiore di 0 E
# maggiore di 2", che si semplifica in `t > 2`. La condizione t < 0 non viene
# MAI testata: il primo termine e' del tutto inutile.
if 0 < temperatura > 2:
    print("mai raggiunto per i negativi")

# ✅ Si scrive la condizione POSITIVA e la si nega.
if not 0 <= temperatura <= 2:
    print(f"temperatura fuori range: {temperatura}")

# Il vantaggio della forma negata: la condizione dentro il `not` e' quella che
# il dominio detta ("la temperatura sta fra 0 e 2"), quindi la posso verificare
# a occhio contro la consegna. `0 < t > 2` richiede di espandere mentalmente
# la catena per controllarla.
#
# La regola: un confronto concatenato si legge come una catena di
# disuguaglianze in matematica. `a < b < c` ha senso; `a < b > c` e'
# sintatticamente legale e quasi sempre un refuso.
#
# E' uno dei punti in cui python batte js in espressivita': li' devo scrivere
# `t >= 0 && t <= 2`, ripetendo t. Vale la pena usarlo, ma nella forma giusta.


# --- da es_11 ---
# INTERVALLI: [start, end) — inizio incluso, fine escluso.
#
# Non e' un capriccio: serve a rendere gli intervalli COMPONIBILI. Con
# [start, end), due intervalli adiacenti — [1, 2) e [2, 3) — coprono tutto
# senza sovrapporsi, e nessun elemento viene contato due volte ne' perso.
#
#   if start <= valore < end:     # <- l'asimmetria e' voluta
#
# Con `<` da entrambi i lati (l'errore che avevo fatto) sparisce il primo
# istante: filtrando i log da mezzanotte, tutti i record di mezzanotte esatta
# venivano scartati. Con `<=` da entrambi i lati, invece, il record di
# mezzanotte finirebbe sia nel report di lunedi' sia in quello di martedi'.
#
# E' la stessa convenzione dello slicing di python: range(0, 3) da' 0, 1, 2.
