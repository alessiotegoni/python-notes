"""
16 - Queue: il pattern produttore/consumatore

IN DUE RIGHE
Una Queue e' un nastro trasportatore: da una parte qualcuno ci mette
sopra il lavoro, dall'altra N worker lo prendono e lo eseguono.
Serve quando il lavoro ARRIVA nel tempo, invece di essere una lista
gia' nota in partenza.


==============  QUANDO SERVE (e quando no)  ==============

Se hai gia' la lista di tutto cio' che va fatto, non ti serve una coda:
gather o TaskGroup bastano e sono piu' semplici (file 07).

La Queue serve quando:
  - il lavoro arriva a flusso continuo e non sai quanto sara' (messaggi
    da un websocket, righe di un file enorme, job da un webhook);
  - vuoi un numero FISSO di worker che consumano una quantita' variabile
    di lavoro (un pool di 5 consumatori per 10.000 elementi);
  - vuoi disaccoppiare chi produce da chi consuma, cosi' che il primo
    non debba aspettare il secondo.

Differenza con il Semaphore (file 12): il semaforo mette un tetto a
task che esistono comunque tutte insieme (10.000 coroutine di cui 5
attive). Con la coda esistono solo 5 worker e gli elementi in attesa
sono dati in memoria, molto piu' leggeri. Con numeri grandi, la coda
vince.


======================  L'API  ======================

    q = asyncio.Queue(maxsize=0)   # 0 = illimitata

    await q.put(x)      # inserisce; se la coda e' piena ASPETTA
    x = await q.get()   # estrae; se la coda e' vuota ASPETTA
    q.task_done()       # "ho finito di lavorare l'elemento preso"
    await q.join()      # aspetta che tutti gli elementi siano task_done

    q.put_nowait(x) / q.get_nowait()  # versioni che sollevano invece
                                      # di aspettare (QueueFull/QueueEmpty)

`maxsize` e' la BACKPRESSURE, ed e' la parte piu' utile: se i consumatori
sono piu' lenti dei produttori, la coda si riempie e `put` si blocca,
rallentando automaticamente chi produce. Senza maxsize, un produttore
veloce che legge un file da 50GB se lo carica tutto in memoria.

Varianti: asyncio.LifoQueue (pila, l'ultimo arrivato esce per primo) e
asyncio.PriorityQueue (esce prima l'elemento con priorita' piu' bassa,
si mettono dentro tuple `(priorita', dato)`).


===========  COME SI FERMANO I CONSUMATORI  ===========

Un consumatore e' un `while True`: da solo non finisce mai. Due modi:

  1) join + cancel  (quello della demo 1, il piu' pulito)
     `await q.join()` ritorna quando tutto e' stato lavorato, poi
     cancelli i worker che sono fermi su `await q.get()`.

  2) sentinella
     Metti in coda N valori speciali (es. None), uno per worker, e ogni
     worker esce quando lo riceve. Utile se i worker devono fare
     pulizia prima di uscire, o se non puoi cancellarli.
"""

import asyncio
import random

# ============  DEMO 1: pool di worker con join + cancel  ============


async def consumatore(nome: str, coda: asyncio.Queue):
    """Cicla per sempre: prende un elemento, lo lavora, dichiara di aver finito."""
    while True:
        elemento = await coda.get()
        try:
            durata = random.uniform(0.1, 0.4)
            await asyncio.sleep(durata)
            print(f"  [{nome}] lavorato '{elemento}' in {durata:.2f}s")
        finally:
            # Va SEMPRE chiamato, anche se la lavorazione fallisce:
            # altrimenti q.join() non ritornera' mai.
            coda.task_done()


async def demo_pool():
    print("=== demo 1: 3 worker per 10 elementi ===")

    coda = asyncio.Queue()
    for i in range(1, 11):
        coda.put_nowait(f"job-{i}")

    worker = [
        asyncio.create_task(consumatore(f"worker {i}", coda)) for i in range(1, 4)
    ]

    # Aspetta che il contatore interno della coda torni a zero.
    await coda.join()
    print("  tutti i job sono stati lavorati")

    # I worker sono sospesi su `await coda.get()`: vanno cancellati a mano.
    for w in worker:
        w.cancel()
    await asyncio.gather(*worker, return_exceptions=True)


# ============  DEMO 2: backpressure con maxsize  ============


async def produttore(coda: asyncio.Queue, quanti: int):
    for i in range(1, quanti + 1):
        await coda.put(i)  # si blocca quando la coda e' piena
        print(f"  [prod] inserito {i} (in coda: {coda.qsize()})")
    await coda.put(None)  # sentinella: dice al consumatore di fermarsi


async def consumatore_lento(coda: asyncio.Queue):
    while True:
        elemento = await coda.get()
        if elemento is None:  # sentinella
            print("  [cons] ricevuta sentinella, esco")
            return
        await asyncio.sleep(0.3)
        print(f"  [cons] consumato {elemento}")


async def demo_backpressure():
    """
    Il produttore e' istantaneo, il consumatore ci mette 0.3s a elemento.
    Con maxsize=2 il produttore va avanti solo di due passi e poi si
    ferma, invece di riempire la memoria: la coda regola il ritmo da sola.
    """
    print("\n=== demo 2: backpressure (maxsize=2) ===")

    coda = asyncio.Queue(maxsize=2)
    await asyncio.gather(produttore(coda, 5), consumatore_lento(coda))


# ============  DEMO 3: PriorityQueue  ============


async def demo_priorita():
    print("\n=== demo 3: coda con priorita' ===")

    coda = asyncio.PriorityQueue()
    for priorita, nome in [
        (3, "email di riepilogo"),
        (1, "reset password"),
        (2, "notifica push"),
    ]:
        coda.put_nowait((priorita, nome))

    while not coda.empty():
        priorita, nome = await coda.get()
        print(f"  priorita' {priorita}: {nome}")


async def main():
    await demo_pool()
    await demo_backpressure()
    await demo_priorita()


asyncio.run(main())


# ############################################################
# --- da es_16 --- Code e worker: cosa ho imparato sbagliando
# ############################################################
#
# IN DUE RIGHE
# Due errori veri su una coda di worker: la sentinella che ferma i worker era
# una stringa (e un job si chiamava come lei), e un handler che sollevava
# uccideva il worker fino a bloccare tutta la coda.



# ==================  1. LA SENTINELLA NON PUO' ESSERE UN DATO  ==================
#
# Se la sentinella che ferma i worker e' una stringa, e nella coda passano
# stringhe, prima o poi arriva un dato identico alla sentinella e un worker si
# ferma credendo di aver ricevuto lo stop.
#
# Il caso reale: i job erano nomi di documenti e la sentinella era "worker-0".
# Passando un job che si chiamava davvero "worker-0", quel documento non veniva
# mai lavorato. Verificato: 2 job su 3.

_STOP = object()  # oggetto unico: nessun dato puo' avere questa identita'


async def worker_con_sentinella(queue: asyncio.Queue, lavorati: list[str]) -> None:
    """Esce quando pesca la sentinella; sopravvive ai job che sollevano."""
    while True:
        # Il `get` sta FUORI dal try: `task_done()` compensa il `get`, e se la
        # cancellazione arriva mentre il worker e' fermo qui, il finally
        # chiamerebbe task_done per un elemento mai ricevuto. Chiamarlo piu'
        # volte del dovuto solleva ValueError.
        job = await queue.get()

        try:
            # `is` e non `==`: identita', non uguaglianza di valore. E' l'unico
            # confronto che nessun dato puo' soddisfare per caso.
            if job is _STOP:
                return

            # Un `while True` che processa elementi non puo' lasciar propagare
            # l'errore di un singolo elemento: un dato malformato spegnerebbe un
            # pezzo di infrastruttura. Verificato: con tutti i job che sollevano
            # i worker muoiono tutti, nessuno chiama piu' task_done, e
            # `queue.join()` NON RITORNA MAI.
            #
            # `Exception` e non `BaseException`: la CancelledError deve
            # continuare a passare, altrimenti il worker non si spegne piu'.
            try:
                if job.startswith("rotto"):
                    raise RuntimeError(f"{job} illeggibile")
                lavorati.append(job)
            except Exception:
                pass  # un job rotto non produce risultato ma non ferma il pool
        finally:
            queue.task_done()


async def demo_sentinella() -> None:
    print("=" * 60, "\n1. SENTINELLA E WORKER CHE SOPRAVVIVONO\n", "=" * 60)

    queue: asyncio.Queue = asyncio.Queue()
    lavorati: list[str] = []
    numero_worker = 2

    # I job entrano per primi, le sentinelle DOPO: una per worker, cosi' ognuno
    # ne trova esattamente una. Mettendole nella stessa lista dei job funziona
    # solo perche' la coda e' FIFO, ma nessuno garantisce che un worker veloce
    # non ne prenda due, lasciando un altro fermo su get() per sempre.
    for job in ["doc1", "worker-0", "rotto-1", "doc2"]:
        queue.put_nowait(job)
    for _ in range(numero_worker):
        queue.put_nowait(_STOP)

    workers = [
        asyncio.create_task(worker_con_sentinella(queue, lavorati))
        for _ in range(numero_worker)
    ]
    await asyncio.gather(*workers)

    print("  lavorati:", lavorati)
    print("  -> 'worker-0' e' un DOCUMENTO e viene lavorato, non scambiato per stop")
    print("  -> 'rotto-1' fallisce ma non uccide il worker")


# ==================  2. join() + cancel(): il pattern del pool  ==================
#
# Il pool canonico, senza sentinelle: i worker sono `while True` e da soli non
# finiscono mai, quindi vanno cancellati dopo che `join()` e' tornato.


async def demo_pool_con_join() -> None:
    print("\n" + "=" * 60, "\n2. join() + cancel()\n", "=" * 60)

    queue: asyncio.Queue = asyncio.Queue()
    risultati: list[str] = []

    # La coda si riempie PRIMA di lanciare i worker: altrimenti un worker veloce
    # la trova vuota e resta fermo su un get() che non arrivera' mai.
    for job in ["a", "b", "c", "d"]:
        queue.put_nowait(job)

    async def worker() -> None:
        while True:
            job = await queue.get()
            try:
                await asyncio.sleep(0.01)
                risultati.append(f"ok:{job}")
            except Exception:
                pass
            finally:
                queue.task_done()

    workers = [asyncio.create_task(worker()) for _ in range(2)]

    # `join()` ritorna quando OGNI elemento messo in coda ha avuto il suo
    # `task_done()`. Non sa niente dei worker: conta solo gli elementi.
    await queue.join()

    for task in workers:
        task.cancel()
    # `return_exceptions=True` e' giusto qui: le eccezioni attese sono
    # esattamente le CancelledError, e non devono far esplodere la pulizia.
    await asyncio.gather(*workers, return_exceptions=True)

    print("  risultati:", sorted(risultati))


# ==================  3. PriorityQueue: tuple confrontate campo per campo  ======


async def demo_priorita_e_parita() -> None:
    print("\n" + "=" * 60, "\n3. PriorityQueue E LA PARITA' DI PRIORITA'\n", "=" * 60)

    queue: asyncio.PriorityQueue = asyncio.PriorityQueue()

    # A parita' di priorita' python passa a confrontare il SECONDO campo. Con
    # una stringa funziona (ordine alfabetico) e non me ne accorgo.
    for priorita, nome in [(3, "bassa"), (1, "urgente"), (1, "anche-urgente")]:
        queue.put_nowait((priorita, nome))

    ordine = []
    while not queue.empty():
        _, nome = await queue.get()
        ordine.append(nome)
        queue.task_done()

    print("  ordine di lavorazione:", ordine)

    # Ma con un oggetto NON confrontabile al secondo posto, il TypeError arriva
    # SOLO quando due priorita' coincidono: un bug che appare a caso, in
    # funzione dei dati.
    class Documento:
        def __init__(self, nome):
            self.nome = nome

    fragile: asyncio.PriorityQueue = asyncio.PriorityQueue()
    fragile.put_nowait((1, Documento("a")))
    fragile.put_nowait((2, Documento("b")))
    print("  priorita' diverse -> nessun problema")

    try:
        fragile.put_nowait((1, Documento("c")))  # stessa priorita' del primo
        while not fragile.empty():
            fragile.get_nowait()
    except TypeError as errore:
        print("  stessa priorita' ->", type(errore).__name__, errore)

    # La forma robusta: un contatore incrementale IN MEZZO, che rompe la parita'
    # prima che il confronto arrivi all'oggetto.
    #     queue.put_nowait((priorita, contatore, oggetto))
    robusta: asyncio.PriorityQueue = asyncio.PriorityQueue()
    for contatore, (priorita, nome) in enumerate([(1, "x"), (1, "y"), (2, "z")]):
        robusta.put_nowait((priorita, contatore, Documento(nome)))

    ordine = []
    while not robusta.empty():
        _, _, documento = robusta.get_nowait()
        ordine.append(documento.nome)
    print("  con il contatore in mezzo:", ordine)



async def main_es16() -> None:
    await demo_sentinella()
    await demo_pool_con_join()
    await demo_priorita_e_parita()


if __name__ == "__main__":
    asyncio.run(main_es16())
