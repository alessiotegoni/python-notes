"""
21 - submit/as_completed oppure run_in_executor? Due mondi, non due stili

LA RISPOSTA IN DUE RIGHE
Non sono due modi di scrivere la stessa cosa. `executor.submit()` +
`as_completed()` e' l'API SINCRONA di concurrent.futures: blocca il thread
che la chiama. `loop.run_in_executor()` e il fratello `asyncio.to_thread()`
sono il PONTE verso asyncio: restituiscono qualcosa di awaitabile, e il
loop resta libero.

    il tuo programma NON ha un event loop  ->  submit + as_completed
    il tuo programma HA un event loop      ->  run_in_executor / to_thread

Usare il primo dentro una coroutine e' l'errore del file 05 travestito:
il loop si congela esattamente come con time.sleep.


==================  I DUE MONDI, IN CONCRETO  ==================

MONDO 1 - concurrent.futures, sincrono

    with ProcessPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(lavoro, i) for i in range(5)]
        for future in as_completed(futures):     # <- BLOCCA qui
            print(future.result())

    Non c'e' nessun `async`, nessun `await`, nessun asyncio.run.
    E' parallelismo puro in uno script normale, ed e' la scelta GIUSTA
    quando il programma non e' asincrono: piu' semplice, meno pezzi.

MONDO 2 - asyncio

    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=5) as executor:
        risultati = await asyncio.gather(
            *(loop.run_in_executor(executor, lavoro, i) for i in range(5))
        )

    Stesso identico executor, stesso identico lavoro nei processi.
    La differenza e' solo CHI ASPETTA: nel mondo 1 aspetta il thread
    principale (fermo); nel mondo 2 aspetta l'event loop, che nel
    frattempo continua a servire le altre coroutine.


===============  DUE `as_completed` CON LO STESSO NOME  ===============

E' la trappola peggiore, perche' il codice sembra giusto.

    from concurrent.futures import as_completed   # SINCRONO, blocca
    asyncio.as_completed(...)                     # ASYNC, si awaita (file 17)

Fanno la stessa cosa concettuale ("dammeli in ordine di arrivo") in due
mondi diversi. Se importi quello sbagliato dentro una coroutine, il
programma funziona e da' i risultati giusti: semplicemente ogni altra
cosa nel loop resta ferma finche' non finisce. Vedi demo 2.


===========  I DUE FUTURE NON SONO LA STESSA CLASSE  ===========

    concurrent.futures.Future   -> quello che ti restituisce submit()
    asyncio.Future              -> quello che awaiti (file 10)

Non sono intercambiabili e non ereditano l'uno dall'altro:
`await executor.submit(f)` solleva "'Future' object can't be awaited".
Hanno metodi dal nome uguale ma semantica diversa: `cf_future.result()`
BLOCCA finche' il risultato non c'e', mentre `asyncio_future.result()`
solleva InvalidStateError se non e' ancora pronto.

Il ponte ufficiale, quando ti trovi in mano un future sincrono:

    asyncio.wrap_future(cf_future)   -> asyncio.Future awaitabile

Serve davvero quando una libreria di terze parti ti restituisce un
concurrent.futures.Future e tu sei dentro codice async. Vedi demo 4.


=============  to_thread OPPURE ThreadPoolExecutor?  =============

`asyncio.to_thread(fn, *args, **kwargs)` e' una scorciatoia per
`run_in_executor` sull'executor DI DEFAULT del loop. Quindi la domanda
non e' "quale dei due", ma "mi basta il pool condiviso?".

    to_thread                        ThreadPoolExecutor tuo + run_in_executor
    ------------------------------   --------------------------------------
    pool condiviso, creato da solo   pool tuo, lo crei e lo chiudi tu
    max_workers = min(32, core+4)    max_workers lo decidi tu
    accetta **kwargs                 solo argomenti posizionali
    propaga i contextvars            NON li propaga
    solo thread                      thread O processi

Le tre righe che contano:

1) NESSUN TETTO PROPRIO. to_thread usa il pool condiviso del loop: se
   lanci 500 to_thread, competono con tutto il resto dell'applicazione
   per gli stessi ~28 thread. Quando ti serve un limite DEDICATO (es. un
   driver di database legacy che tollera max 4 connessioni), ti crei il
   tuo ThreadPoolExecutor. In alternativa, il tetto lo metti con un
   Semaphore (file 12) e to_thread va benissimo.

2) I KWARGS. run_in_executor accetta solo argomenti posizionali, quindi
   per passare parole chiave serve functools.partial:

       await loop.run_in_executor(ex, partial(salva, path, encoding="utf-8"))
       await asyncio.to_thread(salva, path, encoding="utf-8")   # e basta

3) I CONTEXTVARS. to_thread copia il contesto corrente, run_in_executor
   no. Se usi i contextvars per il request-id nei log (pattern comune in
   FastAPI), dentro run_in_executor quel valore NON c'e'. Vedi demo 5.

Per i PROCESSI non esiste nessuna scorciatoia tipo to_thread: l'unica
strada da asyncio e' run_in_executor con un ProcessPoolExecutor. E' il
motivo per cui negli altri file i processi compaiono sempre in quella
forma.


===================  DUE DETTAGLI CHE MORDONO  ===================

L'ORDINE DEI RISULTATI. Con as_completed la lista che costruisci e' in
ordine di COMPLETAMENTO, non di sottomissione. Se ti serve l'ordine
originale, usa `executor.map()` (che lo preserva) oppure fai restituire
al lavoro anche il suo indice. E' la stessa avvertenza del file 17.

DOVE CREARE IL POOL. Negli esempi il pool sta dentro un `with` a ogni
chiamata, perche' e' didattico. In un'applicazione vera avviare un
processo costa decine di millisecondi: il pool si crea UNA volta
all'avvio (nel lifespan di FastAPI) e si riusa. Nota anche che uscire
dal `with` chiama shutdown(wait=True), che e' bloccante: dentro una
coroutine e' l'ultima riga che blocca il loop, breve ma reale.


=====================  QUANTO COSTA SBAGLIARE  =====================

Le demo 2 e 3 fanno lo stesso identico calcolo nei processi e ci mettono
lo stesso tempo. Cambia solo quanto resta bloccato il loop, misurato sul
ritardo di una coroutine che chiede di essere risvegliata ogni 50 ms:

    demo 2, as_completed sincrono ->  ritardo massimo  790 ms
    demo 3, run_in_executor       ->  ritardo massimo   22 ms

790 ms sono, in un server web, tutte le altre richieste ferme.


==========================  RIASSUNTO  ==========================

    script sincrono, voglio parallelismo    -> submit + as_completed
    app async, lavoro CPU-bound             -> run_in_executor + ProcessPool
    app async, libreria sincrona bloccante  -> to_thread
    app async, mi serve un pool dedicato    -> run_in_executor + pool mio
    ho in mano un cf.Future e sono in async -> asyncio.wrap_future
"""

import asyncio
import contextvars
import time
from concurrent.futures import (
    ProcessPoolExecutor,
    ThreadPoolExecutor,
    as_completed,
)
from functools import partial

# Il contesto della "richiesta corrente": lo stesso pattern con cui in
# FastAPI si porta il request-id fin dentro i log.
richiesta_corrente = contextvars.ContextVar("richiesta", default="nessuna")

# Tarato per durare circa un secondo su 4 processi: abbastanza da rendere
# il blocco del loop misurabile nelle demo 2 e 3.
PESO = 20_000_000


def lavoro_cpu(indice: int, peso: int = PESO) -> str:
    """
    CPU-bound. Sta al livello superiore del modulo perche' i processi la
    ricevono via pickle: una funzione annidata o una lambda non sarebbero
    serializzabili.
    """
    totale = 0
    for i in range(peso):
        totale += i * i
    return f"lavoro {indice} finito"


def lavoro_bloccante(secondi: float) -> str:
    """Sincrona e bloccante: il caso tipico della libreria senza versione async."""
    time.sleep(secondi)
    return f"atteso {secondi}s"


def leggi_contesto() -> str:
    """Legge il contextvar da dentro un altro thread."""
    return richiesta_corrente.get()


# ============  DEMO 1: il mondo sincrono  ============


def demo_sincrona():
    """
    Il codice della domanda: nessun asyncio, parallelismo puro.
    In uno script normale e' la scelta corretta e piu' semplice.
    """
    print("=== demo 1: submit + as_completed (nessun asyncio) ===")
    inizio = time.perf_counter()

    risultati: list[str] = []
    with ProcessPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(lavoro_cpu, i) for i in range(4)]
        for future in as_completed(futures):
            risultati.append(future.result())

    print(f"  {risultati}")
    print(f"  ordine di COMPLETAMENTO, non di sottomissione")
    print(f"  totale: {time.perf_counter() - inizio:.2f}s")


# ============  DEMO 2: lo stesso codice dentro una coroutine  ============


async def battito(etichetta: str, battiti: int = 40, intervallo: float = 0.05):
    """
    Chiede di essere risvegliata ogni `intervallo` secondi e misura di
    quanto arriva in RITARDO. E' il tester del loop: a loop libero il
    ritardo e' di pochi millisecondi, e il ritardo massimo coincide con
    la durata del blocco piu' lungo subito.
    """
    ritardo_massimo = 0.0
    ultimo = time.perf_counter()

    for _ in range(battiti):
        await asyncio.sleep(intervallo)
        adesso = time.perf_counter()
        ritardo_massimo = max(ritardo_massimo, adesso - ultimo - intervallo)
        ultimo = adesso

    print(
        f"  [{etichetta}] ritardo massimo del loop: {ritardo_massimo * 1000:.0f} ms"
    )


async def demo_as_completed_blocca():
    """
    Identico alla demo 1, ma dentro una coroutine. Il risultato e' giusto
    e i tempi del calcolo sono giusti: l'unico danno e' che per tutta la
    durata il loop non risponde piu' a nessun altro.
    """
    print(
        "\n=== demo 2: as_completed sincrono dentro una coroutine (SBAGLIATO) ==="
    )

    async def blocca():
        with ProcessPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(lavoro_cpu, i, PESO) for i in range(4)]
            # Questo for e' un ciclo sincrono: non contiene nessun await,
            # quindi il loop non ha un solo punto in cui riprendere il
            # controllo finche' non sono arrivati tutti i risultati.
            return [f.result() for f in as_completed(futures)]

    async with asyncio.TaskGroup() as tg:
        tg.create_task(battito("demo 2"), name="battito-2")
        tg.create_task(blocca(), name="blocco-sincrono")


# ============  DEMO 3: la versione corretta  ============


async def demo_run_in_executor():
    """
    Stesso executor, stesso lavoro nei processi, ma awaitato: i puntini
    non si interrompono mai, perche' il loop e' libero mentre i processi
    calcolano.
    """
    print("\n=== demo 3: run_in_executor (CORRETTO) ===")
    loop = asyncio.get_running_loop()

    async def calcola():
        with ProcessPoolExecutor(max_workers=4) as executor:
            return await asyncio.gather(
                *(
                    loop.run_in_executor(executor, lavoro_cpu, i, PESO)
                    for i in range(4)
                )
            )

    async with asyncio.TaskGroup() as tg:
        tg.create_task(battito("demo 3"), name="battito-3")
        tg.create_task(calcola(), name="calcolo-async")


# ============  DEMO 4: il ponte tra i due mondi  ============


async def demo_wrap_future():
    """
    Quando una libreria ti consegna un concurrent.futures.Future e tu sei
    dentro codice async, wrap_future e' l'adattatore ufficiale.
    """
    print("\n=== demo 4: wrap_future ===")

    with ThreadPoolExecutor(max_workers=2) as executor:
        futuro_sincrono = executor.submit(lavoro_bloccante, 0.3)
        print(f"  tipo ottenuto da submit: {type(futuro_sincrono).__name__}")

        try:
            await futuro_sincrono
        except TypeError as errore:
            print(f"  await diretto -> TypeError: {errore}")

        futuro_async = asyncio.wrap_future(futuro_sincrono)
        print(f"  dopo wrap_future: {await futuro_async}")


# ============  DEMO 5: to_thread contro un pool dedicato  ============


async def demo_to_thread_vs_pool():
    """
    Le tre differenze pratiche: il tetto, i kwargs, i contextvars.
    """
    print("\n=== demo 5: to_thread vs ThreadPoolExecutor dedicato ===")
    loop = asyncio.get_running_loop()
    richiesta_corrente.set("req-42")

    # 1) I CONTEXTVARS
    print(
        f"  to_thread vede il contesto:        {await asyncio.to_thread(leggi_contesto)}"
    )
    with ThreadPoolExecutor(max_workers=1) as executor:
        visto = await loop.run_in_executor(executor, leggi_contesto)
        print(f"  run_in_executor vede il contesto: {visto}")

    # 2) I KWARGS: run_in_executor prende solo posizionali, servono partial.
    with ThreadPoolExecutor(max_workers=1) as executor:
        risultato = await loop.run_in_executor(
            executor, partial(lavoro_bloccante, secondi=0.1)
        )
        print(f"  kwargs via partial: {risultato}")
    print(
        f"  kwargs diretti:     {await asyncio.to_thread(lavoro_bloccante, secondi=0.1)}"
    )

    # 3) IL TETTO: sei attese da 0.2s in un pool da 2 thread vanno in fila
    #    (tre giri = ~0.6s); con to_thread partono tutte insieme (~0.2s).
    inizio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as executor:
        await asyncio.gather(
            *(
                loop.run_in_executor(executor, lavoro_bloccante, 0.2)
                for _ in range(6)
            )
        )
    print(f"  pool dedicato da 2 thread: {time.perf_counter() - inizio:.2f}s")

    inizio = time.perf_counter()
    await asyncio.gather(
        *(asyncio.to_thread(lavoro_bloccante, 0.2) for _ in range(6))
    )
    print(f"  to_thread (pool condiviso): {time.perf_counter() - inizio:.2f}s")


async def main():
    await demo_as_completed_blocca()
    await demo_run_in_executor()
    await demo_wrap_future()
    await demo_to_thread_vs_pool()


# I processi figli re-importano questo modulo: senza la guardia, su Windows
# ogni figlio rieseguirebbe le demo e nascerebbero processi all'infinito.
if __name__ == "__main__":
    demo_sincrona()
    asyncio.run(main())


# ============================================================
# --- da es_17 e es_19 ---
# IL gather VA DENTRO IL `with` DELL'EXECUTOR
# ============================================================
#
# IN DUE RIGHE
# Uscire dal `with` di un executor chiama shutdown(wait=True), che e' SINCRONO
# e BLOCCANTE. Se lo faccio prima di aver atteso i future, blocco l'event loop
# per tutta la durata dei calcoli — cioe' rifaccio esattamente il problema che
# l'executor serviva a risolvere.
#
# ❌ Il gather e' FUORI: sembra funzionare (i risultati arrivano, perche'
#    shutdown aspetta), ma per tutta l'attesa il loop e' fermo e non serve
#    nessun altro.
#
#     with ProcessPoolExecutor(max_workers=n) as executor:
#         futures = [loop.run_in_executor(executor, calcola, d) for d in docs]
#     return await asyncio.gather(*futures)
#
# ✅ Il gather e' DENTRO: l'attesa e' asincrona, il loop resta libero, e la
#    chiusura del pool avviene quando non c'e' piu' niente da attendere
#    (quindi shutdown e' istantaneo).
#
#     with ProcessPoolExecutor(max_workers=n) as executor:
#         return await asyncio.gather(
#             *(loop.run_in_executor(executor, calcola, d) for d in docs)
#         )
#
# Come si verifica: si fa girare un contatore in parallelo alla pipeline. Con
# la forma giusta il contatore avanza durante i calcoli; con quella sbagliata
# resta a zero.
# Prova eseguibile: exercises/es_17_offload/review/corrected_offload.py
#
#
# ---- Il pool va RIUSATO, non creato per un task ----
#
# Creare un ProcessPoolExecutor per un solo lavoro e' la cosa piu' costosa che
# si possa fare: su Windows (spawn) ogni figlio AVVIA UN INTERPRETE PYTHON DA
# ZERO e reimporta tutti i moduli — decine o centinaia di millisecondi contro
# un calcolo che ne dura pochi. In produzione se ne crea uno all'avvio e lo si
# tiene per tutta la vita del processo: in FastAPI, nel lifespan.
#
#
# ---- to_thread e il limite del default executor ----
#
#     await asyncio.to_thread(funzione_bloccante, argomento)
#
# La forma moderna (3.9+), da preferire a loop.run_in_executor(None, ...).
# Riceve la funzione e i suoi argomenti SEPARATI: scrivere
# `to_thread(funzione(argomento))` la eseguirebbe SUBITO, nel loop — cioe'
# esattamente cio' che sto cercando di evitare.
#
# Usa il DEFAULT executor del loop, che ha un limite di min(32, cpu_count + 4)
# thread: con 500 documenti non ottengo 500 thread, ottengo una coda. Si
# configura con loop.set_default_executor(...).
