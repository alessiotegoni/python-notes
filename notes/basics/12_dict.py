# Collezioni di dati ordinate, non indicizzate, modificabili e non permettono duplicati (li permettono ma il valore scritto dopo sovrascrive il precedente)

persona = {
    "nome": "Luca",
    "cognome": "Rossi",
    "eta": 35,
    "residenze": [{ "citta": "milano", "coordinate": (55, 45) }]
}

persona = dict(nome="Luca", cognome="Rossi", eta=35)

# Quanti elementi ci sono dentro

print(len(persona))
print("nome" in persona)

# Accedere agli elementi

# Errore se la key non esiste
persona["nome"]
# Ritorna None se la key non esiste
# Il secondo parametro viene utilizzato
# come default se la key non esiste
persona.get("nome", "Sconosciuto")

# Non ritorna direttamente una list ma un ibrido es. dict_values
persona.keys()
persona.values()

# Ritorna una lista (dict_items) di tuple (Object.entries() in js)
print(persona.items())

from collections import defaultdict

# Modificare elementi

# Errore se non esiste la key
persona["nome"] = "Marco"
persona.update({ "nome": "anna" })

altra_persona = { "nome": "Gabriele" }

# | = Union

# Tocca il dict originale
persona |= altra_persona
# Crea un dict nuovo
persona_nuova = persona | altra_persona

# Aggiungere elementi

persona["professione"] = "Netturbino"
persona.update({ "professione": "Developer" })

# Rimuovere elementi

# Errore se la key non esiste
# Se passato un secondo parametro viene utilizzato
# come default
nome = persona.pop("nome", "Non trovato")

# Rimuove ultimo elemento
ultimo_valore = persona.popitem()

# Ritorna dict vuoto
# persona.clear()

# del persona["nome"]
# del persona

for p in persona:
    print("key:", p)
    print("value:", persona[p])

for key in persona.keys():
    print("value:", key)

for value in persona.values():
    print("value:", value)

for key, value in persona.items():
    print(key, value)

# Copiare dict

persona_copiata = persona.copy()
persona_copiata = dict(persona)

print(persona)

user = { "id": None, "name": None }

# Crea un nuovo dict assegnando a tutte le keys
# passate dentro la list lo stesso valore scritto
# come secondo argomento
user = dict.fromkeys(["id", "name"], None)

###### challenge #######

challenge = { "id": 1, "name": "John", "age": 30, "city": "Berlin" }
# transformed = [
#     (k, v.upper())
#     for k, v in challenge.items()
#     if isinstance(v, str)
# ]
# print(dict(transformed))

# Dict comprehension

transformed = {
    k.upper(): v.lower()
    for k, v in challenge.items()
    if isinstance(v, str)
}
print(transformed)


# --- da es_08, es_10, es_16, es_19 ---
# LA SENTINELLA: dev'essere impossibile da confondere con un dato vero.
#
# Il problema si presenta ogni volta che serve un valore speciale che dica
# "assente", "fine dello stream", "fermati". Se scelgo un valore che appartiene
# al dominio dei dati, prima o poi quel dato arriva davvero e il codice lo
# scambia per il segnale.

# Il caso in cui ci sono cascato (es_16): una coda di worker dove i job sono
# nomi di documenti (stringhe), e la sentinella per far uscire i worker era la
# stringa "worker-0". Passando un job che si chiamava davvero "worker-0", il
# worker che lo pescava si fermava credendo di aver ricevuto lo stop, e quel
# documento non veniva mai lavorato.

_MISSING = object()   # <- la forma canonica

# `object()` crea un'istanza unica: nessun dato puo' avere quella identita'.
# Si confronta con `is` (identita'), non con `==` (valore).

config = {"debug": None, "model": "gpt-4o"}

precedente = config.get("debug", _MISSING)
if precedente is _MISSING:
    print("la chiave non c'era")
else:
    print("la chiave c'era e valeva", precedente)   # <- qui: None e' un valore!

# Perche' None NON va bene come sentinella universale: None e' un valore che i
# dati veri possono avere. `config.get("debug")` restituisce None sia se la
# chiave manca sia se vale None, e i due casi vanno distinti — in es_10 la
# differenza era fra "cancella la chiave all'uscita" e "rimettici None".


# --- da es_01, es_18 ---
# defaultdict: SI' per gli accumulatori, NO per oggetti con un ciclo di vita.

from collections import defaultdict

# GIUSTO: il valore di default e' innocuo e sostituibile. 0 e' il neutro della
# somma, e una chiave creata per sbaglio non fa danni.
costi: defaultdict[str, float] = defaultdict(float)
for record in [{"model": "gpt-4o", "costo": 0.5}, {"model": "gpt-4o", "costo": 0.3}]:
    costi[record["model"]] += record["costo"]
print(dict(costi))

# SBAGLIATO (es_18): defaultdict(asyncio.Future) in un bus di risposte.
# defaultdict crea il valore AL PRIMO ACCESSO A QUALUNQUE CHIAVE, compreso
# l'accesso in LETTURA. Due conseguenze verificate:
#
#   1. una risposta per un id che nessuno aspettava veniva conservata e
#      consegnata a chi arrivava dopo — una cache involontaria, non un
#      "buttare via" come prometteva la docstring;
#   2. ogni id mai toccato lasciava un Future nel dict per sempre: su un
#      websocket a lunga vita, memoria che cresce senza limite.
#
# Un Future e' una promessa: crearne una che nessuno ha chiesto significa
# avere in giro promesse che nessuno mantiene. In lettura si usa `.get()`,
# che non crea niente.


# --- da es_01 ---
# L'ORDINE DELLE CHIAVI NON E' UN CONTRATTO.

pricing = {"gpt-4o": {"input": 0.005, "output": 0.015}}

# SBAGLIATO: funziona solo perche' le chiavi sono scritte in quest'ordine.
# Se arriva {"output": ..., "input": ...} — stesso significato — i due prezzi
# si invertono IN SILENZIO: nessuna eccezione, solo numeri sbagliati.
prezzo_input, prezzo_output = pricing["gpt-4o"].values()

# GIUSTO: le chiavi si leggono per nome.
prezzi = pricing["gpt-4o"]
prezzo_input, prezzo_output = prezzi["input"], prezzi["output"]

# Da python 3.7 l'ordine di inserimento e' garantito, ma questo significa solo
# "l'ordine in cui le chiavi sono state inserite" — che dipende da chi
# costruisce il dict, non da me.


# --- da es_13 ---
# Iterare un dict produce le sue CHIAVI: `list(d.keys())` e' superfluo, e
# `zip(d, valori)` accoppia direttamente i nomi ai risultati.

nomi_e_risultati = dict(zip({"a": 1, "b": 2}, ["primo", "secondo"]))
print(nomi_e_risultati)   # {'a': 'primo', 'b': 'secondo'}

# L'errore che facevo: tenere due liste allineate per posizione e navigarle
# con `chiavi[i]` dentro un enumerate. E' zip reinventato a mano — abitudine
# da js, dove zip non esiste.


# --- da es_05 ---
# Il merge con ** e' SUPERFICIALE: un dict annidato viene rimpiazzato per
# intero, non fuso. Stessa semantica dello spread in js.
base = {"limits": {"max_tokens": 1024, "top_p": 1}}
override = {"limits": {"max_tokens": 2048}}
print({**base, **override})   # -> top_p e' SPARITO

# Dentro una funzione, per costruire il risultato, `merged.update(config)` in
# un ciclo batte lo spread `{**merged, **config}`: quello ricostruisce un dict
# nuovo a ogni giro, ricopiando tutto (lavoro quadratico).
# Il principio: IMMUTABILE AL CONFINE, MUTABILE DENTRO. Cio' che conta e' che
# il chiamante non veda mai i SUOI oggetti cambiare; il dict locale che ho
# creato io e' affar mio.
