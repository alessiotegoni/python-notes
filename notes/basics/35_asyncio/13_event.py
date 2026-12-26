"""
13 - Event: aspettare che "sia successo qualcosa"

IN UNA FRASE
Un Event e' un semaforo stradale con due stati: rosso (clear) e verde
(set). Tutte le coroutine che fanno `await event.wait()` restano ferme
al rosso; nell'istante in cui qualcuno chiama `event.set()` scatta il
verde e ripartono TUTTE insieme.


==============  LA DIFFERENZA CON LOCK E SEMAPHORE  ==============

Lock e Semaphore rispondono a "posso entrare?" -> regolano l'ACCESSO a
una risorsa, e fanno passare uno (o N) per volta.
Event risponde a "e' arrivato il momento?" -> e' un SEGNALE, e sblocca
tutti quanti nello stesso momento. Non c'e' niente da rilasciare, non
c'e' proprietario, non c'e' una fila.

    Lock       -> mutua esclusione, 1 per volta, chi entra deve uscire
    Semaphore  -> N per volta, un tetto alla concorrenza
    Event      -> un flag on/off, sblocca tutti gli attendenti


======================  L'API (4 metodi)  ======================

    event = asyncio.Event()

    await event.wait()   # se e' rosso aspetta; se e' GIA' verde
                         # ritorna subito, senza sospendere
    event.set()          # verde: risveglia tutti quelli in attesa
    event.clear()        # torna rosso: i prossimi wait() si bloccheranno
    event.is_set()       # -> bool, controllo senza aspettare

Il dettaglio importante e' che `set()` e' PERSISTENTE, non e' un impulso.
Chi arriva a fare wait() dieci secondi dopo il set trova gia' verde e non
si blocca. Questo elimina un'intera classe di bug: non puoi "perderti" il
segnale perche' sei arrivato tardi.
`clear()` non risveglia nessuno e non blocca chi e' gia' passato: rimette
solo il rosso per i wait() futuri.

NB: set() non e' una coroutine, non va awaitata. Solo wait() lo e'.


======================  QUANDO SI USA  ======================

  - "sistema pronto": N worker partono solo dopo che la connessione al
    DB / il caricamento della configurazione e' completo (demo 1);
  - segnale di spegnimento: un ciclo infinito che a ogni giro controlla
    `if stop_event.is_set(): break` (demo 2);
  - startup gate: mille richieste in coda che partono tutte insieme
    quando il servizio dichiara di essere caldo.

Se invece devi passare DEI DATI e non solo un segnale, l'Event e' lo
strumento sbagliato: usa asyncio.Queue (produttore/consumatore) o un
Future (file 10) se il valore e' uno solo.
"""

import asyncio
from asyncio import Event

# ============  DEMO 1: il meccanismo di base  ============


async def waiter(event: Event):
    print("waiting for the event to be set")
    await event.wait()
    print("event has been set, continuing execution")


async def setter(event: Event):
    await asyncio.sleep(2)
    event.set()
    print("event has been set!")


async def demo_base():
    print("--- demo 1: un waiter e un setter ---")
    event = asyncio.Event()
    await asyncio.gather(waiter(event), setter(event))


# ============  DEMO 2: sblocca TUTTI insieme  ============


async def worker(worker_id: int, pronto: Event):
    print(f"[worker {worker_id}] aspetto il via")
    await pronto.wait()
    print(f"[worker {worker_id}] parto!")
    await asyncio.sleep(0.5)
    return f"worker {worker_id} finito"


async def inizializzazione(pronto: Event):
    print("[init] carico la configurazione...")
    await asyncio.sleep(1)
    pronto.set()  # da' il via a tutti e tre i worker nello stesso istante
    print("[init] tutto pronto, via libera")


async def demo_via_libera():
    """
    I tre worker si mettono in attesa, restano fermi 1 secondo e poi
    ripartono tutti e tre nello stesso momento: nessuna fila, nessun
    turno.
    """
    print("--- demo 2: un set() sblocca tutti gli attendenti ---")

    pronto = asyncio.Event()

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(worker(i, pronto)) for i in range(1, 4)]
        tg.create_task(inizializzazione(pronto))

    print([task.result() for task in tasks])

    # L'evento resta verde: chi arriva ora non aspetta nulla.
    print(f"is_set() dopo: {pronto.is_set()}")
    await worker(99, pronto)


# ============  DEMO 3: segnale di spegnimento con clear()  ============


async def polling(stop: Event):
    """Cicla finche' qualcuno non alza il flag di stop."""
    giri = 0
    while not stop.is_set():
        giri += 1
        print(f"[polling] giro {giri}")
        await asyncio.sleep(0.3)
    print(f"[polling] fermato dopo {giri} giri")


async def demo_stop():
    print("--- demo 3: event come segnale di stop ---")

    stop = asyncio.Event()
    print(stop.is_set())
    task = asyncio.create_task(polling(stop))

    await asyncio.sleep(1)
    stop.set()  # il ciclo esce al controllo successivo, in modo pulito
    await task

    # clear() riporta il flag a rosso: l'evento e' riutilizzabile.
    stop.clear()
    print(f"is_set() dopo clear(): {stop.is_set()}")


async def main():
    await demo_base()
    await demo_via_libera()
    await demo_stop()


asyncio.run(main())


# ============================================================
# --- da es_15 ---
# IL POLLER INTERROMPIBILE: aspettare "l'intervallo OPPURE lo stop"
# ============================================================
#
# ❌ Con asyncio.sleep, quando lo stop viene alzato durante l'attesa il ciclo
#    FINISCE COMUNQUE DI DORMIRE prima di accorgersene. Con interval=30 (un
#    poller realistico) lo spegnimento si prende fino a 30 secondi di ritardo,
#    e chi ferma il servizio non capisce perche' non termini.
#
#     while not stop.is_set():
#         campiona()
#         await asyncio.sleep(interval)
#
# ✅ `stop.wait()` si risveglia NELL'ISTANTE in cui l'evento viene alzato;
#    wait_for le mette sopra il tetto dell'intervallo.
#
#     while not stop.is_set():
#         campiona()
#         try:
#             await asyncio.wait_for(stop.wait(), timeout=interval)
#         except TimeoutError:
#             pass   # l'intervallo e' scaduto senza stop: si continua
#
# Qui il TimeoutError NON e' un errore: e' IL CASO NORMALE, quello in cui
# nessuno ha chiesto di fermarsi. Ed e' proprio per questo che il commento sul
# `pass` serve — un `except: pass` senza spiegazione e' indistinguibile da un
# errore ingoiato.
#
# E' il pattern standard di ogni loop periodico interrompibile, e si ritrova
# nei task di background di FastAPI.
#
#
# ---- N attese su un evento, non una sola ----
#
# La proprieta' chiave di Event: una volta chiamato set(), TUTTI i wait()
# successivi passano subito, anche quelli futuri. (E' la differenza con una
# Condition, dove chi arriva dopo la notifica resta fermo.)
#
# La forma per cui Event esiste e' N coroutine gia' in volo, ciascuna ferma
# sul cancello:
#
#     async def gated(job):
#         await gate.wait()
#         return await job()
#     await asyncio.gather(*(gated(j) for j in jobs))
#
# Con una sola attesa fuori (`await gate.wait()` e poi lancio tutto) il
# risultato osservabile e' identico, ma andrebbe bene anche un semplice flag
# booleano. La forma con N attese serve quando i job non sono tutti disponibili
# nello stesso punto del codice, o quando ciascuno deve fare del setup PRIMA di
# mettersi in attesa del via.
