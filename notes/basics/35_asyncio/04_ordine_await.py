"""
04 - L'ordine degli await non cambia il tempo totale

Identico al file 03, ma qui si aspetta prima task2 (2s) e poi task1 (1s).
Il totale resta 2 secondi.

Perche': le due task sono gia' entrambe in esecuzione sul loop. `await`
non le avvia e non le mette in coda, chiede solo "il risultato e'
pronto?". Quando arriva il turno di `await task1`, task1 ha gia' finito
da un secondo: il risultato e' li' pronto e l'await ritorna subito.

L'unica cosa che cambia e' l'ordine delle print di main, non il momento
in cui il lavoro viene svolto.

Regola pratica: crea TUTTE le task prima, poi awaitale. Se invece scrivi
`await create_task(a); await create_task(b)` torni al sequenziale del
file 02, perche' b viene creata solo dopo che a e' finita.

Output atteso (~2.00s):
    Do something with 1...
    Do something with 2...
    Done with 1                <- task1 finisce a 1s, ma nessuno la sta aspettando
    Done with 2
    Task 2 fully completed
    Task 1 fully completed     <- ritorna istantaneamente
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
    result2 = await task2
    print("Task 2 fully completed")
    result1 = await task1
    print("Task 1 fully completed")
    return [result1, result2]


t1 = time.perf_counter()

results = asyncio.run(main())
print(results)

t2 = time.perf_counter()
print(f"Finished in {t2 - t1:.2f} seconds")
