"""
02 - Coroutine: sono LAZY (la differenza numero 1 con le Promise JS)

In python ci sono 3 tipi di oggetti "awaitabili":
  - Coroutine  (quello che in js chiameresti "promise", ma pigro)
  - Task       (una coroutine schedulata sull'event loop -> vedi file 03)
  - Future     (il mattone di basso livello sotto le Task -> vedi file 10)

DIFFERENZA CHIAVE CON JAVASCRIPT
    // js: la richiesta parte QUI, anche senza await
    const p = fetchData(1);

    # python: qui non parte NIENTE. Ottieni solo un oggetto coroutine.
    c = fetch_data(1)

Una coroutine e' come una ricetta: chiamare la funzione ti da' il
foglio con le istruzioni, non il piatto cucinato. Il codice parte solo
quando qualcuno la mette sul fuoco, e i modi sono due:
  - `await c`                -> la esegue e aspetta il risultato
  - `asyncio.create_task(c)` -> la affida all'event loop (file 03)

CONSEGUENZA IMPORTANTE, visibile in questo file:
Qui `task1` e `task2` sono coroutine, NON task. `await task1` la esegue
da zero fino alla fine, poi `await task2` fa lo stesso. Nessuna
concorrenza: il totale resta 3 secondi, esattamente come il file 01.
Mettere `async`/`await` non rende il codice concorrente da solo.

Output atteso (~3.00s): "Done with 1" arriva PRIMA di "Do something with 2"
"""

import asyncio
import time


async def fetch_data(param):
    print(f"Do something with {param}...")
    await asyncio.sleep(param)
    print(f"Done with {param}")
    return f"Result of {param}"


async def main():
    task1 = fetch_data(1)  # Could be awaited directly
    task2 = fetch_data(2)  # Could be awaited directly
    result1 = await task1
    print("Task 1 fully completed")
    result2 = await task2
    print("Task 2 fully completed")
    return [result1, result2]


t1 = time.perf_counter()

# Senza asyncio.run() non esiste un event loop e la coroutine non parte:
# `print(main())` stamperebbe <coroutine object main at 0x...>.
# asyncio.run() crea il loop, esegue la coroutine e chiude il loop.
results = asyncio.run(main())
print(results)

t2 = time.perf_counter()
print(f"Finished in {t2 - t1:.2f} seconds")
