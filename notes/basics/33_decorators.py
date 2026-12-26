import functools
from collections.abc import Callable
from datetime import datetime, timedelta
from time import sleep, time

# Un Decoratore e' una funzione che riceve come argomento la
# funzione a cui verra passato, deve ritornare
# un'altra funzione che chiama al suo interno la funzione
# passata come parametro, possono essere eseguite
# operazioni prima e dopo la chiamata


# Decoratore
def timer_dec(fn):
    # *args = fare pack

    # Vanno passati i due tipi di args in modo tale che
    # la funzione dentro il decoratore accetti anche
    # key word args senno accettera solo positional args

    @functools.wraps(fn)
    def enhanced_fn(*args, **kwargs):
        start_time = time()

        # *args = fare unpack
        result = fn(*args, **kwargs)
        end_time = time()
        print(f"Task time: {end_time - start_time} seconds")
        return result

    return enhanced_fn


# Per passare parametri custom al decoratore
# andrebbe wrappato il decoratore che riceve la funzione
# come arg con un'altra funzione che ritornera il decoratore


def morgan(down: bool):
    def decorator(fn: Callable):
        @functools.wraps(fn)
        def greet(*args, **kwargs):
            print("Sono morgan")
            if down:
                print("e sono problematico")
            return fn(*args, **kwargs)

        return greet

    return decorator


@morgan(down=True)
@timer_dec
def brew_tea(tea_type: str, sleep_time: int):
    print(f"Brewing {tea_type} tea...")
    sleep(sleep_time)
    print("Tea is ready!")


print(brew_tea.__name__)


@morgan(down=False)
@timer_dec
def make_matcha(matcha_type: str, sleep_time: int):
    print(f"Making {matcha_type} matcha...")
    sleep(sleep_time)
    print("Matcha is ready!")
    return f"Drink matcha by {datetime.now() + timedelta(minutes=30)}"


brew_tea("matcha", 3)
print(make_matcha(matcha_type="milked", sleep_time=2))


# --- da es_09 ---
# `*args, **kwargs` E' L'UNICA FIRMA VALIDA PER UN WRAPPER.

import functools

# Un decoratore prende una funzione e NE METTE UN'ALTRA AL SUO POSTO. La
# funzione restituita diventa, per tutto il mondo esterno, la funzione
# originale — quindi deve poter accettare qualunque cosa quella accettasse.
# E siccome un decoratore generico non sa cosa sta decorando, l'unica firma
# possibile e' quella universale.

def log_calls(history):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):        # <- non `def wrapper():`
            history.append(fn.__name__)
            return fn(*args, **kwargs)       # <- e li inoltro tutti
        return wrapper
    return decorator

# L'errore che avevo fatto: `def wrapper():` senza argomenti. Il decoratore
# funzionava sulle funzioni senza parametri (quelle dei test) e su tutte le
# altre dava:
#   TypeError: f() takes 0 positional arguments but 2 were given
#
# In js e' la stessa ragione per cui un wrapper si scrive `(...args) => fn(...args)`
# e non `() => fn()`: fissare la firma rompe il contratto di ogni funzione che
# non ha esattamente quella firma.

storico = []

@log_calls(storico)
def saluta(nome, saluto="ciao"):
    return f"{saluto} {nome}"

print(saluta("Alessio"), storico)

# LA LEZIONE DI METODO: i test di quell'esercizio erano tutti verdi. Una suite
# verde dice che il codice fa quel che i test chiedono, non che e' corretto.


# --- da es_09 ---
# functools.wraps: cosa protegge davvero.
#
# Senza, la funzione decorata perde __name__, __doc__, le annotazioni e la
# firma: diventa "wrapper" per chiunque la ispezioni. Per FastAPI e' fatale,
# perche' FastAPI LEGGE LE ANNOTAZIONI della funzione per generare validazione
# e documentazione OpenAPI — un decoratore senza wraps sopra un endpoint gli fa
# perdere di vista tutti i parametri.

print(saluta.__name__)   # 'saluta' grazie a wraps; senza sarebbe 'wrapper'


# --- da es_09 ---
# Il contatore appiccicato al wrapper invece di una variabile con nonlocal.

def count_calls(fn):
    @functools.wraps(fn)
    def counter(*args, **kwargs):
        counter.calls += 1        # funziona perche' il corpo viene valutato
        return fn(*args, **kwargs)  # solo ALLA CHIAMATA, quando counter esiste
    counter.calls = 0             # gia' nello scope della closure
    return counter

# Il vantaggio su `nonlocal`: cosi' `.calls` e' leggibile dall'esterno, che e'
# precisamente cio' che serve.
# (Un type checker si lamenta — le funzioni non dichiarano attributi arbitrari —
# e la soluzione pulita sarebbe una piccola classe o un cast.)


# --- da es_09 ---
# memoize scritto a mano ESISTE GIA': e' functools.cache.

from functools import cache, lru_cache

# La versione a mano, per vedere cosa c'e' dentro:
def memoize(fn):
    cache_interna: dict[tuple, object] = {}
    @functools.wraps(fn)
    def wrapper(*args):
        # La chiave e' LA TUPLA DEGLI ARGOMENTI: `args` e' gia' una tupla, non
        # serve convertirla, ed e' hashable finche' lo sono i suoi elementi.
        # `not in` (e non cache.get) distingue "mai calcolato" da "calcolato e
        # vale None".
        if args not in cache_interna:
            cache_interna[args] = fn(*args)
        return cache_interna[args]
    return wrapper

# L'errore che avevo fatto: usare una LISTA come cache e cercarci dentro con
# next(). Una cache serve a rispondere "l'ho gia' visto?" IN TEMPO COSTANTE:
# scorrendo una lista, piu' la cache cresce piu' diventa lenta — nel caso
# peggiore memoizzare costa piu' che ricalcolare, cioe' la cache lavora contro
# il suo scopo.

# In produzione si usa quella della libreria standard:
@cache                 # = lru_cache(maxsize=None), nessun limite
def quadrato(n):
    return n ** 2

@lru_cache(maxsize=128)   # tiene le 128 chiamate piu' recenti
def cubo(n):
    return n ** 3

print(quadrato(4), cubo(3), quadrato.cache_info())
# Gli argomenti devono essere HASHABLE (str, numeri, tuple, frozenset):
# liste, dict e set non si possono usare come chiave.
# Prova eseguibile: exercises/es_09_decorators/playground_lru_cache.py
