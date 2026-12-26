"""
20 - Vedere tutto su una timeline: viztracer

A COSA SERVE
Fin qui hai capito i concetti leggendo delle print. Questo file te li fa
VEDERE: viztracer registra ogni chiamata di funzione con il suo istante
di inizio e fine, e poi disegna una timeline nel browser dove ogni
coroutine, thread e processo ha la sua corsia.

E' lo strumento che risponde a "ma cosa sta succedendo davvero?".


======================  COME SI USA  ======================

Dalla cartella del progetto, con il .venv attivo:

    # 1. traccia ed apre subito il grafico nel browser
    viztracer --log_async --open notes/basics/35_asyncio/20_visualizza_con_viztracer.py

    # 2. oppure: salva e apri dopo
    viztracer --log_async -o traccia.json notes/basics/35_asyncio/20_visualizza_con_viztracer.py
    vizviewer traccia.json

Se `viztracer` non e' nel PATH, usa la forma lunga:

    .venv/Scripts/python.exe -m viztracer --log_async --open <file.py>

    --log_async   OBBLIGATORIO con asyncio: mette ogni Task su una corsia
                  separata. Senza, vedi solo lo stack del loop e non
                  capisci chi e' chi.
    --open        apre il browser a fine registrazione
    -o file.json  dove salvare (con .html ottieni un file unico da
                  mandare in giro)

I processi figli vengono tracciati automaticamente (per escluderli:
--ignore_multiprocess).


==================  COME SI LEGGE IL GRAFICO  ==================

L'interfaccia e' Perfetto UI. Comandi essenziali:

    W / S       zoom avanti / indietro
    A / D       scorri a sinistra / destra
    click       seleziona un blocco e mostra durata e stack in basso
    M           marca la selezione (utile per misurare un intervallo)

Sulla sinistra ci sono le corsie. In questo script ne vedrai una
venticinquina, divise cosi':

    pid 29800 (MainProcess)
        MainThread              <- il thread che fa girare l'event loop
        io-richiesta-0, ...     <- una corsia per coroutine (--log_async)
        Dummy-1, Dummy-2, ...   <- i thread creati da to_thread
    pid 33676 (SpawnProcess-1)  <- i processi del pool, pid DIVERSO
    pid 15160 (SpawnProcess-2)
    ...

DAI SEMPRE UN NOME ALLE TASK: la corsia prende il nome della task.

    asyncio.create_task(scarica(url), name=f"download {url}")

Senza, ti ritrovi venti corsie chiamate Task-1, Task-2... e il grafico
diventa illeggibile. E' lo stesso consiglio del file 19, qui pero' si
vede subito quanto pesa.


==============  COSA CERCARE, FASE PER FASE  ==============

FASE 1 - 5 coroutine I/O
    Cinque barre che si SOVRAPPONGONO nel tempo, tutte sulla stessa
    corsia di processo/thread. E' la concorrenza: un thread solo, cinque
    lavori in corso. Tra un blocco e l'altro la corsia e' vuota: quello
    e' il tempo in cui il loop dorme aspettando i timer.

FASE 2 - una coroutine bloccante
    Un unico blocco PIENO e lungo, e nient'altro accanto. Per tutta la
    sua durata non c'e' nessun altro blocco da nessuna parte: e' il file
    05 reso visibile, il loop congelato.

FASE 3 - to_thread
    Compaiono corsie nuove nello STESSO processo (stesso pid nel nome).
    I blocchi si sovrappongono davvero perche' e' attesa, non calcolo.

FASE 4 - ProcessPoolExecutor
    Compaiono corsie con un pid DIVERSO. Qui i blocchi di calcolo sono
    davvero paralleli: e' l'unico punto del file in cui due CPU lavorano
    nello stesso istante.

PROVA CHE VALE LA PENA FARE
Traccia anche il file 14 e confronta la fase "8 thread" con la fase
"8 processi": nella prima i blocchi sono affiancati ma il tempo totale
non scende, nella seconda scendono davvero in parallelo. E' il GIL,
disegnato.

    viztracer --log_async --open notes/basics/35_asyncio/14_gil_thread_vs_processi.py
"""

import asyncio
import sys
import time
from concurrent.futures import ProcessPoolExecutor


def calcolo_pesante(n: int) -> int:
    """CPU-bound: deve girare in un processo per essere davvero parallelo."""
    totale = 0
    for i in range(n):
        totale += i * i
    return totale


def attesa_bloccante(secondi: float) -> str:
    """Funzione sincrona che aspetta: il caso tipico di to_thread."""
    time.sleep(secondi)
    return f"atteso {secondi}s in un thread"


async def chiamata_io(nome: str, durata: float) -> str:
    """Simula una richiesta di rete: tante di queste convivono benissimo."""
    await asyncio.sleep(durata)
    return f"{nome} completata"


# ============  LE QUATTRO FASI  ============


async def fase_1_coroutine_concorrenti():
    """Cinque attese sovrapposte su un solo thread: totale ~0.5s, non 1.5s."""
    print("[fase 1] 5 coroutine concorrenti")

    # I nomi finiscono sulle corsie del grafico: senza, sarebbero Task-2,
    # Task-3... e non capiresti quale barra e' quale.
    async with asyncio.TaskGroup() as tg:
        for i in range(5):
            tg.create_task(chiamata_io(f"richiesta-{i}", 0.1 + i * 0.1), name=f"io-richiesta-{i}")


async def fase_2_loop_bloccato():
    """Mezzo secondo in cui l'intero event loop e' fermo. Si vede benissimo."""
    print("[fase 2] coroutine bloccante (time.sleep dentro il loop)")

    async def maleducata():
        time.sleep(0.5)

    # Le due chiamate_io partono prima della maleducata, ma non riescono a
    # completarsi finche' lei non molla il loop: nel grafico le loro barre
    # finiscono tutte DOPO il blocco pieno, non durante.
    async with asyncio.TaskGroup() as tg:
        tg.create_task(chiamata_io("vittima-1", 0.1), name="vittima-1")
        tg.create_task(chiamata_io("vittima-2", 0.1), name="vittima-2")
        tg.create_task(maleducata(), name="BLOCCANTE-time-sleep")


async def fase_3_thread():
    """Stesso processo, corsie nuove: i thread di to_thread."""
    print("[fase 3] 3 to_thread")
    await asyncio.gather(*(asyncio.to_thread(attesa_bloccante, 0.4) for _ in range(3)))


async def fase_4_processi():
    """Pid diversi e calcolo davvero simultaneo."""
    print("[fase 4] 4 processi con calcolo CPU-bound")
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=4) as executor:
        await asyncio.gather(
            *(loop.run_in_executor(executor, calcolo_pesante, 3_000_000) for _ in range(4))
        )


async def scenario():
    await fase_1_coroutine_concorrenti()
    await fase_2_loop_bloccato()
    await fase_3_thread()
    await fase_4_processi()
    print("fatto: ora apri la timeline")


def traccia_dal_codice():
    """
    Alternativa alla riga di comando: instrumentare solo un pezzo di
    programma. Utile in un'app vera, dove non vuoi tracciare l'avvio
    ma solo la parte sospetta.

    Limite: cosi' i processi figli NON vengono tracciati (per quelli
    serve il comando `viztracer`). Si lancia con:

        python 20_visualizza_con_viztracer.py --api
    """
    from viztracer import VizTracer

    with VizTracer(log_async=True, output_file="traccia_asyncio.json"):
        asyncio.run(scenario())

    print("\nscritto traccia_asyncio.json -> aprilo con:  vizviewer traccia_asyncio.json")


if __name__ == "__main__":
    if "--api" in sys.argv:
        traccia_dal_codice()
    else:
        asyncio.run(scenario())
