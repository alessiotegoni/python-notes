"""
07 - I quattro modi di lanciare piu' coroutine insieme

Tutti e quattro i blocchi qui sotto fanno la stessa cosa (eseguono
fetch_data(1) e fetch_data(2) in concorrenza), ma con ergonomia diversa.

1) create_task manuale
   Massimo controllo: hai in mano l'oggetto Task, puoi cancellarlo,
   controllarne lo stato, awaitarlo quando ti pare. Scomodo con N
   elementi, e se ti dimentichi di awaitare una task il suo errore
   passa inosservato.

2) gather di coroutine
   `asyncio.gather(*coroutines)` avvolge automaticamente ogni coroutine
   in una task e restituisce la LISTA dei risultati, nell'ordine degli
   argomenti (non nell'ordine di completamento).
   Nota lo `*`: gather vuole gli argomenti separati, non una lista.
   Gestione errori -> file 08.

3) gather di task
   Identico, ma le task erano gia' state create prima. Utile quando
   vuoi tenerne un riferimento e comunque aspettarle tutte insieme.

4) TaskGroup (python 3.11+, la scelta consigliata oggi)
   Un context manager: all'uscita del blocco `async with` aspetta
   automaticamente tutte le task create con tg.create_task().
   Vantaggi su gather:
     - nessuna task puo' sopravvivere al blocco (structured concurrency):
       o finiscono tutte, o vengono cancellate tutte;
     - se una fallisce, le altre vengono cancellate subito;
     - non puoi dimenticarti un await.
   Restituisce oggetti Task, quindi i valori si leggono dopo il blocco
   con `.result()` (dentro il blocco non sono ancora pronti).
   Gestione errori -> file 09.

REGOLA PRATICA
   Vuoi che un fallimento annulli tutto il resto?      -> TaskGroup
   Vuoi tutti i risultati, buoni e cattivi?            -> gather(return_exceptions=True)
   Ti serve controllo fine su una singola operazione?  -> create_task

Output atteso (~2s per blocco, ~8s totali).
"""

import asyncio
import time


async def fetch_data(param):
    await asyncio.sleep(param)
    return f"Result of {param}"


async def main():
    # Create Tasks Manually
    task1 = asyncio.create_task(fetch_data(1))
    task2 = asyncio.create_task(fetch_data(2))
    result1 = await task1
    result2 = await task2
    print(f"Task 1 and 2 awaited results: {[result1, result2]}")

    # Gather Coroutines
    coroutines = [fetch_data(i) for i in range(1, 3)]
    results = await asyncio.gather(*coroutines, return_exceptions=True)
    print(f"Coroutine Results: {results}")

    # Gather Tasks
    tasks = [asyncio.create_task(fetch_data(i)) for i in range(1, 3)]
    results = await asyncio.gather(*tasks)
    print(f"Task Results: {results}")

    # Task Group
    async with asyncio.TaskGroup() as tg:
        results = [tg.create_task(fetch_data(i)) for i in range(1, 3)]
        # All tasks are awaited when the context manager exits.
    print(f"Task Group Results: {[result.result() for result in results]}")

    return "Main Coroutine Done"


t1 = time.perf_counter()

results = asyncio.run(main())
print(results)

t2 = time.perf_counter()
print(f"Finished in {t2 - t1:.2f} seconds")


# ============================================================
# --- da es_13 e es_19 ---
# SCEGLIERLI PER SEMANTICA, NON PER GUSTO
# ============================================================
#
# IN DUE RIGHE
# TaskGroup = tutto o niente (se una fallisce, le altre vengono cancellate).
# gather    = isolamento (ognuna vive per conto suo).
# Non sono due modi di scrivere la stessa cosa: sono due contratti opposti.
#
# Il segnale che ho scelto lo strumento sbagliato (es_19): avevo usato un
# TaskGroup per una pipeline che doveva isolare i fallimenti dei singoli
# documenti, e per farlo funzionare catturavo TUTTE le eccezioni dentro la
# coroutine — cioe' NEUTRALIZZAVO la caratteristica principale dello strumento
# che avevo scelto. Se devo disattivare cio' che rende speciale uno strumento,
# ho scelto lo strumento sbagliato.
#
#     serve isolamento?  -> gather
#     serve tutto o niente? -> TaskGroup
#
# E cio' che ESCE da un TaskGroup e' SEMPRE un ExceptionGroup che *contiene*
# l'errore originale, mai l'errore stesso. E' la differenza principale rispetto
# a gather, ed e' la ragione per cui esiste `except*`.


# ============================================================
# --- da es_12 ---
# CHIAMARE UNA COROUTINE NON LA ESEGUE
# ============================================================
#
# `call(prompt)` costruisce un oggetto coroutine e si ferma li'. In js,
# chiamare una async function avvia subito l'esecuzione fino al primo await;
# in python non parte niente finche' non c'e' un await o un create_task.
#
#     coros = [call(p) for p in prompts]      # istantaneo, non parte niente
#     await asyncio.gather(*coros)            # QUI inizia la concorrenza
#
# La conseguenza pratica, ed e' l'errore che chiunque fa almeno una volta:
#
#     [await call(p) for p in prompts]        # SEQUENZIALE!
#
# Una comprehension con await dentro esegue una chiamata alla volta. La forma
# sembra quasi identica, il comportamento e' completamente diverso, e non c'e'
# nessun segnale: il programma funziona, e' solo N volte piu' lento.
# (In es_14 la sequenzialita' della comprehension era CIO' CHE SERVIVA — ma
# allora e' bene saperlo, perche' e' una proprieta' della forma, non una scelta.)
