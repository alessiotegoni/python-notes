"""
10 - Future: get_running_loop, create_future, set_result

IN UNA FRASE
Un Future e' una scatola vuota che rappresenta un risultato che non c'e'
ancora. Puoi awaitarla, e chi la awaita resta fermo finche' qualcun altro
non ci mette dentro il risultato con set_result().

L'ANALOGIA JS, che qui e' precisa:

    // js
    const p = new Promise((resolve, reject) => { ... });
    resolve(valore);

    # python
    future = loop.create_future()   # come `new Promise(...)`
    future.set_result(valore)       # come `resolve(valore)`
    future.set_exception(errore)    # come `reject(errore)`

Differenza: in js resolve/reject te li da' il costruttore e li usi
subito dentro; in python il future e' un oggetto normale che passi in
giro, e set_result lo chiama chi vuole, quando vuole.


======================  I TRE STATI  ======================

    PENDING   -> creato, nessuno ha ancora messo dentro niente
    FINISHED  -> qualcuno ha chiamato set_result() o set_exception()
    CANCELLED -> qualcuno ha chiamato cancel()

Le transizioni sono a senso unico: un future si risolve UNA volta sola.
Chiamare set_result() due volte solleva InvalidStateError.


==============  CHE DIFFERENZA C'E' CON UNA TASK?  ==============

    Task e' una SOTTOCLASSE di Future.

Un Future e' la scatola e basta: non sa da dove arrivera' il risultato,
aspetta che qualcuno glielo consegni.
Una Task e' una scatola che si riempie DA SOLA: dentro ci ha una
coroutine, l'event loop la fa avanzare e quando la coroutine ritorna,
la Task chiama set_result() su se stessa.

Ecco perche' Task e Future hanno gli stessi metodi (.result(),
.exception(), .cancel(), .done(), .add_done_callback()): sono la stessa
cosa, una con il motore incorporato.


===========  get_running_loop(): a cosa serve davvero  ===========

Restituisce l'event loop che sta girando IN QUESTO MOMENTO. Va chiamata
dentro una coroutine (fuori solleva RuntimeError: no running event loop).

Ti serve solo quando devi usare metodi che vivono sul loop e non hanno
un equivalente nel modulo asyncio:
    loop.create_future()
    loop.run_in_executor(...)          -> file 06
    loop.call_soon_threadsafe(...)     -> vedi sotto
    loop.time()

Nel 95% del codice applicativo non ti serve: usi asyncio.create_task,
asyncio.gather, asyncio.to_thread e non tocchi mai il loop.
NON usare la vecchia asyncio.get_event_loop(): e' deprecata perche' il
suo comportamento cambia a seconda che un loop sia gia' in esecuzione.


==========  QUANDO CREARE UN FUTURE A MANO (il caso vero)  ==========

Nel codice di tutti i giorni non lo fai quasi mai: create_task e gather
bastano. Il caso reale e' UNO, e vale la pena capirlo:

    fare da ponte tra una libreria a callback e async/await

Una libreria vecchia ti dice "chiamami questa funzione quando ho finito"
(callback). Tu vuoi scrivere `risultato = await ...`. Il future e' il
pezzo che traduce l'uno nell'altro: crei la scatola, la awaiti, e nella
callback chiami set_result. Esattamente il "promisify" di node.
Vedi la seconda demo di questo file.
"""

import asyncio
import threading
from asyncio import Future


# ============  DEMO 1: il meccanismo di base  ============


async def set_future_result(future: Future, value: str):
    await asyncio.sleep(2)

    # Da questo istante il future e' FINISHED e chi lo awaitava riparte.
    future.set_result(value)
    print(f"Set the future's result to: {value}")


async def demo_base():
    print("--- demo 1: future risolto da un'altra coroutine ---")

    loop = asyncio.get_running_loop()
    future = loop.create_future()

    # La task e' l'unica cosa che potra' sbloccare il future: se non la
    # creassi, l'await qui sotto resterebbe appeso per sempre.
    asyncio.create_task(set_future_result(future, "Future result is ready"))

    result = await future
    print(f"Received the future's result: {result}")

    # Dopo il risultato il future e' concluso: .done() e' True e
    # .result() restituisce il valore senza await, quante volte vuoi.
    print(f"done={future.done()}  result={future.result()}")


# ============  DEMO 2: il caso d'uso reale (promisify)  ============


def libreria_vecchia_con_callback(valore: int, callback):
    """
    Simula una libreria sincrona/a callback: fa il suo lavoro in un
    thread separato e, quando ha finito, chiama la callback con il
    risultato. Non sa niente di asyncio.
    """
    def lavoro():
        import time

        time.sleep(1)
        callback(valore * 2)

    threading.Thread(target=lavoro, daemon=True).start()


async def raddoppia(valore: int) -> int:
    """
    Trasforma la libreria a callback in qualcosa di awaitabile.
    E' il "promisify" di python.
    """
    loop = asyncio.get_running_loop()
    future = loop.create_future()

    def quando_finisce(risultato: int):
        # ATTENZIONE: questa callback gira in un ALTRO thread.
        # Toccare il future direttamente da li' non e' sicuro, perche'
        # gli oggetti asyncio non sono thread-safe. call_soon_threadsafe
        # accoda l'operazione sull'event loop, che la eseguira' nel suo
        # thread: e' l'unico modo corretto di parlare con il loop da fuori.
        loop.call_soon_threadsafe(future.set_result, risultato)

    libreria_vecchia_con_callback(valore, quando_finisce)

    # Da qui in poi il chiamante scrive semplicemente `await raddoppia(21)`.
    return await future


async def demo_promisify():
    print("--- demo 2: da callback ad await ---")

    # Due chiamate concorrenti: totale ~1s, non 2s.
    risultati = await asyncio.gather(raddoppia(21), raddoppia(50))
    print(f"risultati: {risultati}")


# ============  DEMO 3: errori e cancellazione  ============


async def demo_errori():
    print("--- demo 3: set_exception e cancel ---")

    loop = asyncio.get_running_loop()

    # set_exception: l'await ri-solleva l'eccezione, come un reject.
    future_ko = loop.create_future()
    future_ko.set_exception(ValueError("qualcosa e' andato storto"))
    try:
        await future_ko
    except ValueError as e:
        print(f"[10_future] eccezione ricevuta dall'await: {e}")

    # cancel: chi awaita riceve CancelledError.
    future_cancellato = loop.create_future()
    future_cancellato.cancel()
    try:
        await future_cancellato
    except asyncio.CancelledError:
        print("[10_future] il future era stato cancellato")


async def main():
    await demo_base()
    await demo_promisify()
    await demo_errori()


asyncio.run(main())


# ############################################################
# --- da es_18 --- Il bus di risposte, e il guard che sembra difensivo
# ############################################################
#
# IN DUE RIGHE
# Chi ASPETTA crea il future, non chi consegna. E il controllo
# `if not future.done()` prima di risolverlo non e' paranoia: senza, un SDK che
# richiama la sua callback dopo un timeout fa esplodere l'event loop.
#
#
# ==================  1. CHI ASPETTA CREA IL FUTURE  ==================
#
# Il pattern di ogni client RPC o websocket: mando una richiesta con un id,
# resto in attesa, e quando il messaggio con quell'id torna sblocco esattamente
# chi lo stava aspettando.
#
# SBAGLIATO: `defaultdict(asyncio.Future)` come registro dei pendenti.
# defaultdict crea il valore AL PRIMO ACCESSO A QUALUNQUE CHIAVE, compreso
# l'accesso in LETTURA. Due conseguenze, verificate:
#
#   1. una risposta per un id che nessuno aspettava veniva CONSERVATA e
#      consegnata a chi arrivava dopo. Non e' "buttare via": e' una cache
#      involontaria. In un client RPC significa che una risposta orfana,
#      magari di una richiesta annullata minuti prima, puo' essere consegnata
#      a una richiesta nuova che riusa lo stesso id.
#
#   2. ogni id mai toccato lasciava un Future nel dict per sempre. Su un
#      websocket a lunga vita con id sempre diversi, memoria che cresce senza
#      limite.
#
# GIUSTO: il future nasce SOLO in chi attende, e la voce si rimuove nel finally.
#
#     async def wait_for(self, request_id):
#         future = asyncio.get_running_loop().create_future()
#         self._pending[request_id] = future
#         try:
#             return await future
#         finally:
#             self._pending.pop(request_id, None)   # anche se chi attende
#                                                   # viene cancellato
#
#     def deliver(self, request_id, payload):
#         future = self._pending.get(request_id)    # .get: la lettura non crea
#         if future is not None and not future.done():
#             future.set_result(payload)
#
# La regola generale su defaultdict: e' ottimo quando il valore di default e'
# INNOCUO E SOSTITUIBILE (uno 0 da incrementare, una lista da riempire). E'
# sbagliato quando il valore ha uno STATO e un CICLO DI VITA, perche' crearlo
# per sbaglio ha conseguenze. Un Future e' una promessa: crearne una che
# nessuno ha chiesto significa avere in giro promesse che nessuno mantiene.
#
#
# ==================  2. `del nome` NON CANCELLA L'OGGETTO  ==================
#
#     del future                    # cancella IL NOME LOCALE e basta
#     del self._pending[chiave]     # <- questo cancella la voce del dict
#
# Avevo scritto `del future` dopo il set_result credendo di liberare memoria.
# In python `del` su una variabile rimuove il BINDING; l'oggetto vive finche'
# qualcun altro lo referenzia, e qui lo referenziavano sia il dict sia chi lo
# stava aspettando. Quella riga non faceva assolutamente niente: comunicava
# un'intenzione mai realizzata.
#
#
# ==============  3. IL GUARD `if future.done()` E' NECESSARIO  ==============
#
# Quando avvolgo un SDK a callback e il chiamante rinuncia per timeout, il
# future viene cancellato. Ma IL THREAD DELL'SDK NON LO SA: continua a
# lavorare e piu' tardi chiama comunque la sua callback.
#
#     def set_result_safe(text):
#         if not future.done():        # un future CANCELLATO e' gia' "done"
#             future.set_result(text)
#
# Senza quel controllo, `set_result` su un future gia' risolto solleva
# InvalidStateError DENTRO il loop, stampato come "Exception in callback".
#
# E' un buon esempio di come in asyncio i pezzi si tengano a distanza: la
# robustezza della funzione con il timeout sta tre livelli piu' in basso, in
# una riga che sembrava difensiva e invece era indispensabile.
#
#
# ==================  4. IL PARALLELO CON JS  ==================
#
# loop.create_future() e' `new Promise((resolve, reject) => ...)` con resolve e
# reject estratti fuori dal costruttore: il pattern "deferred", che oggi in js
# ha un nome ufficiale, Promise.withResolvers().
# E la funzione che avvolge l'SDK a callback e' letteralmente il promisify di
# node.
#
# LA DIFFERENZA SOSTANZIALE, ed e' il motivo per cui l'esercizio esiste: in
# node il problema del thread non c'e'. C'e' un solo thread e le callback
# tornano gia' sul loop. In python l'SDK gira DAVVERO altrove, e
# call_soon_threadsafe e' l'unico modo di rientrare.
