"""
09 - TaskGroup, ExceptionGroup ed except*

TaskGroup e' un context manager che contiene un gruppo di task.
Si aggiungono task con tg.create_task(), e all'uscita del blocco
`async with` vengono tutte awaitate automaticamente. Il gruppo tg puo'
anche essere passato a una coroutine, che potra' aggiungere altre task.
Una volta chiuso il blocco non si possono piu' aggiungere task.

TaskGroup e' "tutto o niente": appena una task solleva un'eccezione, le
altre ancora in corso vengono CANCELLATE. Le task gia' completate prima
dell'errore conservano il loro risultato e restano leggibili.

Serve quando un fallimento parziale rende inutile tutto il lavoro
(es. 4 chiamate API che compongono un unico report): cancellare le altre
evita di raccogliere dati incompleti e libera subito le risorse.
Se invece vuoi TUTTI i risultati, buoni e cattivi, usa
gather(return_exceptions=True) (file 08): quello non cancella nulla.

TaskGroup non rilancia mai l'eccezione originale: la impacchetta sempre
in un ExceptionGroup, anche quando a fallire e' una sola task.


===================  except* e gli ExceptionGroup  ===================

Un ExceptionGroup e' un contenitore: dentro ci sono N eccezioni di tipi
diversi, tutte da gestire. Il normale "except" ragiona su UNA eccezione
per volta, quindi con i gruppi puo' solo prendere l'intero contenitore e
lasciarti smistare a mano il contenuto (vedi gestione_manuale sotto).

"except*" ragiona invece sul gruppo. Differenze rispetto a "except":

1) Non e' esclusivo: in un normale try/except parte SOLO il primo ramo
   che combacia. Con except* possono partire PIU' rami sullo stesso
   gruppo, uno per ogni tipo presente al suo interno.
2) La variabile dopo "as" e' sempre un ExceptionGroup, mai l'eccezione
   singola: e' il sotto-gruppo filtrato per quel tipo. Per arrivare alle
   eccezioni vere devi iterare su .exceptions.
3) Cio' che nessun ramo cattura non viene silenziato: viene ri-sollevato
   come nuovo gruppo con le sole eccezioni rimaste.
4) In uno stesso try non puoi mischiare "except" ed "except*".


=============  COME SI LEGGE LO STATO DI UNA TASK  =============

Regole di .result():
  - non ancora finita  -> solleva InvalidStateError
  - cancellata         -> solleva CancelledError
  - finita in errore   -> ri-solleva quella stessa eccezione
  - finita ok          -> restituisce il valore

.exception() e' il gemello che RESTITUISCE l'eccezione invece di
sollevarla (None se e' andata bene), ma su una task cancellata solleva
comunque CancelledError: per questo cancelled() va sempre controllato
per primo.

NB: CancelledError eredita da BaseException, non da Exception.
Un "except Exception" non la intercetta, ed e' voluto: la cancellazione
non e' un errore da gestire, e' un segnale di controllo che deve poter
arrivare fino in fondo.
"""

import asyncio
import time


async def say_after(delay: int, what: str):
    # Exception if the delay is not an integer
    if not isinstance(delay, int):
        raise TypeError(f"'{delay}' is not a valid integer")
    await asyncio.sleep(delay)
    print(what)


async def gestione_manuale():
    """Cattura l'ExceptionGroup con un except normale e lo smista a mano."""
    print(f"--- gestione manuale, started at {time.strftime('%X')} ---")

    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(say_after(1, "hello"))
            tg.create_task(say_after("A", "there"))  # fallisce subito
            tg.create_task(say_after(2, "Stephen"))
        # Await implicito all'uscita del context manager.

    except* TypeError as eg:
        for i, exc in enumerate(eg.exceptions):
            print(f"{i}: {type(exc)}: {exc}")

    print(f"--- finished at {time.strftime('%X')} ---")


async def flaky(exc: Exception):
    await asyncio.sleep(0.1)
    raise exc


async def gestione_con_except_star():
    """Due rami except* partono sullo stesso gruppo, uno per tipo."""
    print("--- except* ---")

    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(flaky(ValueError("valore non valido")))
            tg.create_task(flaky(TypeError("tipo sbagliato")))
            tg.create_task(flaky(ValueError("altro valore non valido")))
    # Entrambi i rami vengono eseguiti: il gruppo contiene sia ValueError
    # che TypeError. Il ramo dei ValueError ne ricevera' due.
    except* ValueError as eg:
        print(f"[09_taskgroup] ramo ValueError, {len(eg.exceptions)} eccezioni")
        for exc in eg.exceptions:
            print(f"  -> {exc}")
    except* TypeError as eg:
        print(f"[09_taskgroup] ramo TypeError, {len(eg.exceptions)} eccezioni")
        for exc in eg.exceptions:
            print(f"  -> {exc}")


async def task_1():
    await asyncio.sleep(1)
    return "Task 1 done"


async def task_2():
    await asyncio.sleep(2)
    return "Task 2 done"


async def task_with_error():
    await asyncio.sleep(1)
    raise ValueError("An error occurred")


async def lettura_stato_task():
    """
    Mostra i tre esiti possibili nello stesso gruppo:
    task_1 completata, task_with_error fallita, task_2 cancellata dal
    gruppo perche' non aveva ancora finito quando e' arrivato l'errore.
    """
    print("--- stato delle task dopo un fallimento ---")

    # Dichiarato fuori dal try: se una create_task sollevasse un'eccezione
    # salteremmo all'except e le variabili definite dentro il blocco non
    # esisterebbero piu' alla riga dove le leggiamo.
    tasks: dict[str, asyncio.Task] = {}

    try:
        async with asyncio.TaskGroup() as tg:
            tasks["task_1"] = tg.create_task(task_1())
            tasks["task_2"] = tg.create_task(task_2())
            tasks["error_task"] = tg.create_task(task_with_error())
    # "except*" pesca dal gruppo solo i ValueError e lascia propagare
    # gli altri tipi di eccezione.
    except* ValueError as eg:
        for exc in eg.exceptions:
            print(f"[09_taskgroup] errore gestito: {exc}")

    for name, task in tasks.items():
        if task.cancelled():
            print(f"[09_taskgroup] {name}: cancellata dal gruppo")
        elif task.exception() is not None:
            print(f"[09_taskgroup] {name}: fallita -> {task.exception()}")
        else:
            print(f"[09_taskgroup] {name}: {task.result()}")


async def main():
    await gestione_manuale()
    await gestione_con_except_star()
    await lettura_stato_task()


asyncio.run(main())
