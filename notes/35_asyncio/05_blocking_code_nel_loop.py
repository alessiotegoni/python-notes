"""
05 - L'errore piu' comune: codice bloccante dentro una coroutine

Unica differenza rispetto al file 03: `await asyncio.sleep(param)` e'
diventato `time.sleep(param)`. Le task ci sono ancora, ma il tempo
totale risale a 3 secondi. La concorrenza e' sparita.

PERCHE'
L'event loop e' UN SOLO thread che fa girare le coroutine a turno. Il
turno di una coroutine finisce solo quando lei incontra un `await` che
la sospende: in quel momento restituisce il controllo al loop, che ne
fa partire un'altra. E' cooperazione volontaria, non prelazione: nessuno
puo' toglierti il turno a forza.

`time.sleep(1)` non cede niente: sta ferma dentro il thread per un
secondo intero. Durante quel secondo il loop e' congelato, quindi non
gira nessun'altra task, nessun timer, nessun handler di rete.

Vale per QUALSIASI chiamata bloccante, non solo per sleep:
  - requests.get(...)          -> versione async: httpx.AsyncClient
  - open(...).read()           -> versione async: aiofiles
  - conn.execute(...) di un driver DB sincrono
  - un calcolo pesante in pure python (un ciclo su milioni di pixel)

DUE MODI PER RISOLVERE
  1) Sostituire la chiamata con la sua versione async (sempre la prima
     scelta se esiste): time.sleep -> asyncio.sleep, requests -> httpx.
  2) Se una versione async non esiste (libreria sincrona, o codice
     CPU-intensivo che non ha nessun "await" da fare), spostarla fuori
     dal thread del loop -> vedi file 06.

Output atteso (~3.00s): identico al file 01, il file sincrono.
"""

import asyncio
import time


async def fetch_data(param):
    print(f"Do something with {param}...")
    # BLOCCANTE: congela l'intero event loop per `param` secondi.
    time.sleep(param)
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
