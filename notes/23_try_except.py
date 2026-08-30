x = 2
# exception handling
try:
    if not type(x) is str:
        raise TypeError("Only string are allowed")
    print(x)
except:
    print("errore")

# Gestisce l'eccezione solamente del tipo di errore se passato
try:
    print(x)
except NameError, TypeError:
    print("x errore di nome")
except EOFError:
    print("x errore di tipo")
else:
    # Se non c'e nessun problema esegui
    print("Nessun errore")
finally:
    print("finally")

x = -1


# Lanciare errore
if x < 0:
    raise Exception('Numero minore di 0')


# --- da es_04 ed es_19 ---
# ATTENZIONE: qui sopra ho scritto `except NameError, TypeError:` senza le
# parentesi. Quella forma funziona SOLO da python 3.14 in poi (PEP 758), e
# solo se non c'e' un `as`. Su python 3.13 o precedente e' un SyntaxError,
# e non fallisce la singola funzione: non si carica proprio il modulo.
# Su 3.14 comunque, appena aggiungo `as exc` le parentesi tornano obbligatorie.
# Quindi la forma da usare sempre e' con le parentesi:

try:
    print(x)
except (NameError, TypeError):
    print("errore di nome o di tipo")

# In python 2 quella stessa riga senza parentesi significava un'altra cosa
# (`except E, var:` legava l'eccezione alla variabile var), quindi chi ha
# qualche anno di python alle spalle la legge al contrario.


# --- da es_09 ed es_17 ---
# `raise` NUDO dentro un except ri-solleva l'eccezione corrente conservando
# messaggio e traceback originali. E' diverso da `raise e` (ripropaga l'oggetto
# ma accorcia la storia) e da `raise TipoNuovo(...) from e` (traduce l'errore).

def riprova(quante_volte):
    for tentativo in range(1, quante_volte + 1):
        try:
            return chiamata_che_puo_fallire()
        except ConnectionError:
            if tentativo == quante_volte:
                raise  # <- nudo: esce l'errore vero, non uno nuovo e vuoto

# L'errore che avevo fatto: `raise exceptions[-1] from e`, dove `exceptions`
# era la tupla dei TIPI da ritentare. `exceptions[-1]` e' una classe, quindi
# `raise ValueError` la istanzia SENZA argomenti: esce un errore con messaggio
# vuoto, di un tipo scelto a caso (l'ultimo della tupla). Chi lo riceve non
# sa niente di cosa e' successo.

# Regola: un'eccezione senza messaggio e' inutile. `raise ValueError` da solo
# costringe chi la riceve ad aprire il sorgente per capire cosa e' andato storto
# — e spesso chi la riceve sono io, tre mesi dopo, da un log di produzione.


# --- da es_04 ---
# `from exc` concatena la causa. Senza, nel traceback compare
# "During handling of the above exception, another exception occurred",
# che e' il modo di python di dire "qui e' successo qualcosa che il
# programmatore non ha dichiarato" (cioe': probabilmente un bug nel gestore).
# Con `from`, compare "The above exception was the direct cause of...".

try:
    temperatura = float("caldo")
except ValueError as exc:
    raise ValueError(f"temperatura non valida: caldo") from exc


# --- da es_06, es_16, es_19 ---
# QUANDO un except largo e' giusto e quando no. Non e' una questione di stile:
# dipende da cosa promette la funzione.
#
#   SBAGLIATO (es_06): catturavo ValueError mentre costruivo un registry, e
#   con lo stesso ramo finivano dentro sia "il dato e' malformato" sia "questo
#   e' un duplicato". Risultato: tre modelli in ingresso, uno solo registrato,
#   e nessun messaggio da nessuna parte. Il codice difensivo aveva trasformato
#   un crash rumoroso (che avrei notato) in dati mancanti (che non noto mai).
#
#   GIUSTO (es_16, es_19): in un pool di worker, o in una pipeline che deve
#   isolare i fallimenti dei singoli documenti, `except Exception` intorno al
#   singolo elemento e' CORRETTO — perche' il contratto della funzione e'
#   proprio "un elemento rotto non ferma gli altri", e l'informazione non va
#   persa: finisce in una lista di falliti che il chiamante riceve.
#
# La domanda da farsi davanti a ogni except: questo errore lo so gestire,
# o lo sto solo mettendo a tacere? Se il ramo e' solo `pass` o `continue`
# e nessuno sapra' mai che e' successo, lo sto mettendo a tacere.
#
# `Exception` (e non `BaseException`) lascia passare KeyboardInterrupt,
# SystemExit e CancelledError: le tre cose che devono sempre propagare.
