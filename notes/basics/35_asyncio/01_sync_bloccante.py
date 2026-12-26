"""
01 - Codice sincrono bloccante (il punto di partenza)

Questo file NON usa asyncio: serve come metro di paragone per tutti
gli altri. Due chiamate che dormono 1s e 2s vengono eseguite una dopo
l'altra, quindi il totale e' 1 + 2 = 3 secondi.

time.sleep() blocca il thread: mentre dorme, quel thread non puo' fare
nient'altro. E' il comportamento che asyncio elimina.

Output atteso (~3.00s):
    Do something with 1...
    Done with 1
    Fetch 1 fully completed
    Do something with 2...
    Done with 2
    Fetch 2 fully completed
"""

import time


def fetch_data(param):
    print(f"Do something with {param}...")
    time.sleep(param)
    print(f"Done with {param}")
    return f"Result of {param}"


def main():
    result1 = fetch_data(1)
    print("Fetch 1 fully completed")
    result2 = fetch_data(2)
    print("Fetch 2 fully completed")
    return [result1, result2]


t1 = time.perf_counter()

results = main()
print(results)

t2 = time.perf_counter()
print(f"Finished in {t2 - t1:.2f} seconds")
