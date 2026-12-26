"""
03 - create_task: qui nasce davvero la concorrenza

Stesso codice del file 02, ma le coroutine vengono avvolte in
`asyncio.create_task(...)`. Il totale scende da 3s a 2s, cioe' al tempo
della piu' lenta: le due attese ora si sovrappongono.

COSA FA ESATTAMENTE create_task
Prende la coroutine e la CONSEGNA all'event loop, che la eseguira'
appena avra' un momento libero. Restituisce subito un oggetto Task.

Attenzione al dettaglio che confonde tutti: create_task schedula subito,
ma il codice della coroutine NON parte in quell'istante. Parte al primo
`await` del chiamante, cioe' quando main() cede il controllo al loop.
L'event loop e' single-thread: finche' main() non si ferma su un await,
nessun altro puo' girare.

La prova, se aggiungi delle print:
    print("Inizio main")                  -> stampata per prima
    t1 = asyncio.create_task(...)         -> nessun output della coroutine
    t2 = asyncio.create_task(...)         -> nessun output della coroutine
    await t1                              -> QUI partono entrambe

`await task` quindi non "fa partire" niente: serve solo a raccogliere il
risultato di un lavoro gia' in corso.

Output atteso (~2.00s):
    Do something with 1...
    Do something with 2...     <- partono insieme
    Done with 1
    Task 1 fully completed
    Done with 2
"""

import asyncio
import time


async def fetch_data(param):
    print(f"Do something with {param}...")
    await asyncio.sleep(param)
    print(f"Done with {param}")
    return f"Result of {param}"


async def main():
    task1 = asyncio.create_task(fetch_data(1))
    task2 = asyncio.create_task(fetch_data(2))
    result1 = await task1
    print("Task 1 fully completed")
    result2 = await task2
    print("Task 2 fully completed")
    return [result1, result2]


t1 = time.perf_counter()

results = asyncio.run(main())
print(results)

t2 = time.perf_counter()
print(f"Finished in {t2 - t1:.2f} seconds")
