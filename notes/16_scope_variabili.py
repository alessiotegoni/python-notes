# ==============================================================================
# SCOPE DELLE VARIABILI: GLOBAL vs NONLOCAL
# ==============================================================================
# 
# 1. GLOBAL:
#    - Utilizzato per accedere e modificare una variabile definita a livello
#      di modulo (lo scope globale più esterno del file).
#    - Senza 'global', qualsiasi assegnazione dentro una funzione creerebbe
#      una nuova variabile locale con lo stesso nome (shadowing).
# 
# 2. NONLOCAL:
#    - Utilizzato all'interno di funzioni annidate (funzione dentro funzione).
#    - Indica che vogliamo usare/modificare la variabile definita nello scope
#      della funzione esterna più vicina (scope 'enclosing'), ESCLUDENDO
#      lo scope globale.
#    - Senza 'nonlocal', l'assegnazione creerebbe una nuova variabile locale
#      nella funzione interna.
# ==============================================================================

x = 400

# Tramite la keyword global stai andando a dire
# di non creare una nuova variabile ma di riutilizzare
# quella con lo scope globale

def funzione():
    global x
    x = 100
    print(x)

funzione()

name = "John"
count = 1

def another():
    color = "blue"
    global count
    count += 1
    print(count)

    def greeting(name):
        # Tramite la keyword nonlocal stai andando a dire
        # di non creare una variabile locale ma di utilizzare
        # quella definita nello scope racchiuso (enclosing) più vicino
        nonlocal color
        color = "red"
        print(color)
        print(name)

    print(color)
    greeting("Dave")


another()


# --- da es_03, es_15, es_19 ---
# nonlocal SERVE SOLO PER ASSEGNARE.
#
# Leggere una variabile dello scope esterno funziona sempre, senza dichiarare
# niente. E' l'ASSEGNAZIONE a renderla locale per default, anche se un nome
# identico esiste fuori.

def make_counter():
    count = 0

    def increment():
        nonlocal count      # senza questo: UnboundLocalError, perche' python
        count += 1          # vedrebbe `count` come locale e si accorgerebbe
        return count        # che la leggo prima di assegnarla

    return increment

contatore = make_counter()
print(contatore(), contatore(), contatore())

# Ogni chiamata a make_counter() crea un `count` nuovo, quindi due contatori
# sono indipendenti: viene gratis dalla closure.
primo, secondo = make_counter(), make_counter()
print(primo(), primo(), "|", secondo())

# In js questo problema non esiste (la closure "vede e scrive" senza dichiarare
# niente), ed e' il motivo per cui nonlocal sorprende arrivando da li'.
#
# Corollario: `nonlocal x` dentro una funzione dove `x` e' GIA' locale e' un
# errore di compilazione. E' l'errore che avevo in un tentativo abbandonato in
# es_02 — l'avevo scartato per istinto, ma la ragione e' questa.
#
# Dove si scrive: IN CIMA alla funzione, non dentro un `if` o un `finally`.
# Tecnicamente e' una dichiarazione di scope e funziona ovunque, ma chi legge
# vuole sapere subito quali nomi sono esterni.


# --- da es_18 ---
# `del nome` CANCELLA IL NOME, non l'oggetto ne' la voce di un dict.

registro = {"a": [1, 2, 3]}
riferimento = registro["a"]

del riferimento          # cancella solo il binding locale
print(registro)          # la lista e' ancora li', referenziata dal dict

del registro["a"]        # <- QUESTO cancella la voce
print(registro)

# L'oggetto vive finche' qualcuno lo referenzia: `del` rimuove un riferimento,
# non distrugge niente. Avevo scritto `del future` credendo di liberare
# memoria, e quella riga non faceva assolutamente nulla.
