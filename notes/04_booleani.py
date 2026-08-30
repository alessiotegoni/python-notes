# Valori False, in js alcuni di questi valori come [] e {}
# sarebbero trattati come true anche se sono vuoti, su python invece no
    # bool(False)
    # bool(None)
    # bool(0)
    # bool("")
    # bool([])
    # bool(())
    # bool({})

list = []
is_empty_list = not bool(list)

if list:
    print(list)
else:
    print("Lista vuota")


# --- da es_02, es_03, es_11 ---
# TRUTHINESS vs `is not None`: testare l'ASSENZA, non la falsita'.
#
# In python 0, "", [], {} e None sono tutti falsy. Quindi `if valore:` non
# distingue "non me l'hanno passato" da "me l'hanno passato e vale zero".

def taglia(testo, max_len=None):
    # SBAGLIATO: con max_len=0 la condizione e' falsa e il taglio non avviene,
    # anche se 0 e' un limite legittimo ("taglia tutto").
    # if max_len:
    #     testo = testo[:max_len]

    # GIUSTO: chiedo se il valore C'E', non se e' vero.
    if max_len is not None:
        testo = testo[:max_len]
    return testo

print(repr(taglia("ciao", 0)))    # '' — con la truthiness sarebbe stato 'ciao'

# La regola: quando None significa "non specificato" e 0 / "" / [] sono valori
# legittimi, il test e' SEMPRE `is not None`.
# E' la stessa ragione per cui in js e' nato `??`: `opts.max ?? 50` esiste
# perche' `opts.max || 50` sostituisce anche lo zero. `is not None` e' il mio ??.


# --- da es_02, es_06, es_07 ---
# NON CONTARE PER RISPONDERE A UNA DOMANDA BINARIA.
#
# Lo stesso riflesso mi e' venuto tre volte, in tre forme diverse:

ruoli = ("system", "user", "assistant")
modelli = ["gpt-4o", "gpt-4o-mini"]

# ❌ bool(len(x))        — es_02, per chiedere "e' non vuoto?"
# ❌ bool([m for m in modelli if m == "gpt-4o"])   — es_06, per "ne esiste uno?"
# ❌ ruoli.count("user") — es_07, per "c'e'?"

# ✅ le forme dirette:
if modelli:                                   # "non vuoto": la truthiness delle
    print("ci sono modelli")                  #  collezioni FA GIA' quel lavoro

if "user" in ruoli:                           # "c'e'?": operatore di appartenenza
    print("ruolo valido")

if any(m == "gpt-4o" for m in modelli):       # "ne esiste almeno uno che...?"
    print("trovato")                          #  any() si ferma al primo True

# Perche' mi viene da js: li' `if (arr.length)` e' l'idioma per "non vuoto"
# (un array vuoto e' truthy, devo passare per .length), e `indexOf(x) !== -1`
# e' stato per anni l'unico modo di scrivere includes.
# In python `in` c'e' da sempre e funziona su liste, tuple, set, dict e stringhe;
# any/all coprono "almeno uno" e "tutti".
