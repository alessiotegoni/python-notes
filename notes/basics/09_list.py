# Collezioni di dati ordinate, indicizzate, modificabili e permettono duplicati

lista_citta = ["milano", "roma", "napoli", "perugia", "bari", "fivizzano"]
mi, ro, *citta_inutili, fiv = lista_citta
print(mi, ro, citta_inutili, fiv)

# Costruttore per creare liste
lista_citta_constr = list(["torino", "bari", "palermo"])

lista_citta[1:3] = ["brescia", "udine"]

# Se si sostituisce piu di un elemento in una list con un solo elemento
# la list lo inserira solo uno
lista_citta[1:4] = ["genova"]

# Appende in fondo alla list (push in js)
lista_citta.append("forli")

# Appende dato uno specifico index (with in js)
lista_citta.insert(1, "forli")

# Estende la lista con un'altra lista (concat js)
lista_citta.extend(lista_citta_constr)
rwondi_estesi = lista_citta + lista_citta_constr

# Rimuove tramite valore (se non presente lancia errore)
lista_citta.remove("milano")

# Rimuove in base ad un index (default -1) e lo ritorna
# (lancia errore se non ci sono elementi per quell'indice)
removed_item = lista_citta.pop(-2)

del lista_citta[-3]

# Rimuove tutta la lista, che quindi non sara piu accessibile
# del lista_citta

# Non rimuove la lista ma la pulisce
lista_citta.clear()

print(lista_citta)

for i in range(len(lista_citta)):
    citta = lista_citta[i]

# List comprehension (shorthand, crea nuove liste)
domains = ["www.google.com", "openai.com", "localhost", "WWW.DATAWITHBARA.COM"]
# Con filtro
cleaned = [
    d.lower().replace("www.", "")
    for d in domains
    if "." in d
]
# Senza filtro
cleaned = [d.lower().replace("www.", "") for d in domains]
# Senza operazioni
cleaned = [d for d in domains if "." in d]

print(cleaned)

# Sorting

# Modifica la lista originale
lista_citta_constr.sort()
lista_citta_constr.sort(reverse=True)

# Non modifica la lista originale (toSorted in js)
nuova_lista_const = sorted(lista_citta_constr)

# Reverse a list

# Modifica la lista originale
lista_citta_constr.reverse()

# Non modifica la lista originale
# toReversed in js ma ritorna un iterator e quindi va convertito in list
nuova_lista_const = list(reversed(lista_citta_constr))

# Le referenza funzionano come js

# Qui utilizza metodi che copiano creando ua nuova list (slice in js)
x = ["udine", "ancona"]
y = x.copy()
y = list(x)
y = x[:]
y[0] = "NYC"

from copy import copy, deepcopy

dee_list = [x, x]

# Copia tutte le referenza comprese quelle interne (structuredClone in js)
deepcopy(x)

# Qui copia la referenza e quindi la list originale verra modificato
copy(x)

# x = ["udine", "ancona"]
# y = x
# y[0] = "NYC"

print(x)

# Pairing

ids = [101, 102, 103]
names = ['ali', 'sara', 'dave']

# Associa ad ogni elemento dei due array una tupla
# Output: [(101, 'Ali'), (102, 'Sara'), (103, 'Dave')]
print(list(zip(ids, names)))

# enumerate ritorna una lista di tuple
# dove il primo elemento e' l'index
for index, value in enumerate(names):
    print(index, value)

# Verificare se valore e' dentro la list
if "ancona" in lista_citta_constr:
    print("ok")


# --- da es_01, es_06 ---
# SE IL reduce CHE STO SCRIVENDO E' UNA SOMMA, UN MINIMO O UN MASSIMO,
# IL BUILTIN ESISTE GIA'.

records = [{"input": 1000, "output": 500}, {"input": 2000, "output": 1000}]

# ❌ reduce con una lambda per fare una somma
# from functools import reduce
# totale = reduce(lambda acc, r: acc + r["input"] + r["output"], records, 0)

# ✅ sum su una generator expression
totale = sum(r["input"] + r["output"] for r in records)
print("totale:", totale)

# reduce in python e' un cittadino di seconda classe: non e' un builtin, sta in
# functools, e Guido ne aveva proposto la rimozione con l'argomento che "una
# somma si scrive con sum". Resta legittimo solo per accumulazioni che nessun
# builtin copre.
# Anche piu' veloce: sum e' implementato in C, reduce con una lambda paga una
# chiamata di funzione per elemento.
# Mi viene da js perche' li' `array.reduce()` e' il modo normale di sommare —
# non esiste un sum.

# Stesso discorso per il minimo (es_06): 9 righe di reduce a mano diventano
modelli = [{"nome": "mini", "prezzo": 0.15}, {"nome": "full", "prezzo": 2.5}]
print("piu' economico:", min(modelli, key=lambda m: m["prezzo"], default=None))
# `key=` e' il criterio, `default=` e' cosa restituire su sequenza vuota:
# insieme coprono anche il ramo del None, quindi sparisce pure la guardia
# iniziale `if not modelli: return None`.


# --- da es_03 ---
# LA LAMBDA CHE RIAVVOLGE UNA FUNZIONE NON SERVE A NIENTE.

nomi = ["Ada", "bob", "Carl"]

# ❌ filter(lambda x: pred(x), items) — la lambda chiama solo pred, con lo
#    stesso argomento: un livello di indirezione che costa una chiamata in
#    piu' per elemento.
# ✅
print(list(filter(str.isupper, "AbC")))
print([n for n in nomi if n.istitle()])

# In js `arr.filter(x => pred(x))` a volte SERVE, perche' filter passa alla
# callback anche index e l'array intero (il caso classico:
# ["1","2","3"].map(parseInt) restituisce [1, NaN, NaN]). In python map e
# filter passano SOLO l'elemento, quindi il wrapper non protegge da niente.
#
# In generale la comprehension e' preferita a map/filter con lambda, perche' si
# legge in un ordine solo invece che dall'interno verso l'esterno. map/filter
# restano ottimi quando la funzione esiste gia' con un nome: map(str.strip, righe).


# --- da es_11 ---
# itertools.groupby: VUOLE I DATI ORDINATI, e i gruppi scadono se avanzo.

from itertools import groupby

record = [
    {"giorno": "2026-07-01", "tokens": 100},
    {"giorno": "2026-07-02", "tokens": 300},
    {"giorno": "2026-07-01", "tokens": 400},
]

def giorno_di(r):
    return r["giorno"]

# 1) groupby raggruppa solo elementi CONSECUTIVI. Senza sorted, lo stesso
#    giorno che compare in posizioni sparse produce piu' gruppi separati, e il
#    dict finale conserva solo l'ultimo.
ordinati = sorted(record, key=giorno_di)
totali = {g: sum(r["tokens"] for r in gruppo) for g, gruppo in groupby(ordinati, key=giorno_di)}
print("con sorted:   ", totali)

senza_sorted = {g: sum(r["tokens"] for r in gruppo) for g, gruppo in groupby(record, key=giorno_di)}
print("senza sorted: ", senza_sorted, "<- il 01 luglio perde 100 token")

# 2) L'iteratore di un gruppo e' valido SOLO finche' non passo al successivo.
#    groupby riusa lo stesso iteratore sottostante, e avanzare lo invalida:
#    `{k: list(g) for k, g in groupby(...)}` va bene (consumo subito), ma
#    tenere i gruppi da parte per processarli dopo da' liste vuote.
#
# Arrivando da SQL o da lodash l'errore e' naturale: li' GROUP BY e groupBy
# ordinano per conto loro.
#
# L'alternativa senza ordinamento e' defaultdict(int): O(n) invece di
# O(n log n) e nessuna trappola. groupby brilla quando i dati sono GIA'
# ordinati (un file di log letto in sequenza), perche' li' e' lazy e funziona
# su file che non entrano in memoria.
