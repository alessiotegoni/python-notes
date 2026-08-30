"""
17 - as_completed e wait: risultati man mano, e "vince il primo"

IN DUE RIGHE
gather e TaskGroup ti danno i risultati TUTTI ALLA FINE. Se ti servono
appena arrivano, o se ti basta il primo che risponde, servono questi due.

    as_completed  -> me li dai uno alla volta, in ordine di arrivo
    wait          -> fermati al primo evento e dimmi chi ha finito


========================  as_completed  ========================

    for prossimo in asyncio.as_completed(tasks):
        risultato = await prossimo

Itera in ORDINE DI COMPLETAMENTO, non in ordine di lista. Utile per
mostrare risultati progressivi all'utente (una barra di avanzamento, una
lista che si popola) invece di far aspettare il totale.

Attenzione: perdi il legame con la posizione originale. Se ti serve
sapere "questo risultato di chi era", non usare il valore di ritorno
nudo: fai restituire alla coroutine anche il suo identificativo, oppure
itera sulle task (vedi demo 1).

Il rovescio della medaglia: as_completed NON e' structured concurrency.
Se esci dal for a meta' (break, eccezione), le altre task restano vive.

ATTENZIONE AL NOME: esiste anche `concurrent.futures.as_completed`, che
si chiama uguale ma e' SINCRONO e blocca il thread che lo chiama. Se lo
importi per sbaglio dentro una coroutine, i risultati sono giusti e il
loop resta congelato. La differenza tra i due mondi e' nel file 21.


==========================  wait  ==========================

    finite, pendenti = await asyncio.wait(tasks, return_when=...)

Non solleva mai le eccezioni delle task: ti restituisce due SET di
oggetti Task, e sei tu a leggerne lo stato con .result()/.exception()
(file 09). return_when puo' essere:

    FIRST_COMPLETED  -> torna appena UNA finisce
    FIRST_EXCEPTION  -> torna appena una fallisce (o quando finiscono tutte)
    ALL_COMPLETED    -> default, come gather ma senza sollevare

Accetta solo Task/Future, non coroutine: vanno avvolte prima in
create_task.

USO TIPICO: "vince il primo". Interroghi tre server con la stessa
domanda, prendi la risposta piu' veloce e cancelli le altre due.


COSA USARE, IN SINTESI
    tutti i risultati insieme, fallimento = annulla tutto  -> TaskGroup
    tutti i risultati insieme, anche gli errori            -> gather(return_exceptions=True)
    i risultati man mano che arrivano                      -> as_completed
    solo il primo che risponde                             -> wait(FIRST_COMPLETED)
"""

import asyncio
import random


async def chiamata(nome: str, durata: float):
    await asyncio.sleep(durata)
    return f"{nome} ha risposto dopo {durata}s"


# ============  DEMO 1: risultati man mano  ============


async def demo_as_completed():
    """
    Le durate sono decrescenti rispetto all'ordine della lista: l'output
    esce al contrario, perche' conta chi finisce prima.
    """
    print("=== demo 1: as_completed ===")

    tasks = [
        asyncio.create_task(chiamata("lento", 1.5)),
        asyncio.create_task(chiamata("medio", 1.0)),
        asyncio.create_task(chiamata("veloce", 0.3)),
    ]

    for prossimo in asyncio.as_completed(tasks):
        print(f"  ricevuto: {await prossimo}")


# ============  DEMO 2: barra di avanzamento  ============


async def scarica(indice: int):
    await asyncio.sleep(random.uniform(0.2, 1.2))
    return indice


async def demo_avanzamento():
    """
    Il caso d'uso vero di as_completed: dare un feedback all'utente
    mentre il lavoro procede, invece di lasciarlo davanti a uno spinner
    finche' non finisce tutto.
    """
    print("\n=== demo 2: avanzamento progressivo ===")

    totale = 8
    tasks = [asyncio.create_task(scarica(i)) for i in range(totale)]

    completati = 0
    for prossimo in asyncio.as_completed(tasks):
        indice = await prossimo
        completati += 1
        barra = "#" * completati + "." * (totale - completati)
        print(f"  [{barra}] {completati}/{totale} (finito il numero {indice})")


# ============  DEMO 3: vince il primo, gli altri si cancellano  ============


async def demo_primo_che_risponde():
    print("\n=== demo 3: wait(FIRST_COMPLETED) ===")

    tasks = {
        asyncio.create_task(chiamata("server europa", 0.3)),
        asyncio.create_task(chiamata("server usa", 0.8)),
        asyncio.create_task(chiamata("server asia", 1.2)),
    }

    finite, pendenti = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)

    # `finite` e' un set: con FIRST_COMPLETED di solito contiene un solo
    # elemento, ma potrebbero essercene due se finiscono nello stesso giro.
    vincitore = finite.pop()
    print(f"  vincitore: {vincitore.result()}")

    # Le altre non servono piu': cancellarle libera connessioni e memoria.
    for task in pendenti:
        task.cancel()
    await asyncio.gather(*pendenti, return_exceptions=True)
    print(f"  cancellate {len(pendenti)} richieste rimaste")


# ============  DEMO 4: wait non solleva le eccezioni  ============


async def fallisce():
    await asyncio.sleep(0.2)
    raise ValueError("boom")


async def demo_wait_errori():
    """
    Differenza pratica con gather: qui l'eccezione non arriva al
    chiamante, resta dentro la task. Devi andartela a prendere.
    """
    print("\n=== demo 4: wait e gli errori ===")

    tasks = {asyncio.create_task(fallisce()), asyncio.create_task(chiamata("ok", 0.4))}
    finite, _ = await asyncio.wait(tasks)  # nessun try/except necessario

    for task in finite:
        errore = task.exception()
        if errore is not None:
            print(f"  task fallita: {errore!r}")
        else:
            print(f"  task ok: {task.result()}")


async def main():
    await demo_as_completed()
    await demo_avanzamento()
    await demo_primo_che_risponde()
    await demo_wait_errori()


asyncio.run(main())


# ============================================================
# --- da es_12 e es_19 ---
# DUE ERRORI CHE HO FATTO CON wait E as_completed
# ============================================================
#
# ---- 1) FIRST_COMPLETED include chi finisce SOLLEVANDO (es_12) ----
#
# "La prima che finisce" comprende chi finisce male: in asyncio finire con
# un'eccezione E' un modo di finire. Un provider giu' che fallisce in un
# millisecondo batte sempre un provider sano che risponde in 200ms.
#
#     done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
#     return done.pop().result()      # <- solleva l'errore del piu' veloce a rompersi
#
# Verificato: con un provider rotto e uno lento ma sano, la funzione sollevava
# invece di restituire la risposta buona. Cioe' il fallback PEGGIORAVA
# l'affidabilita' invece di migliorarla, che e' l'opposto del suo scopo.
#
# La forma giusta cicla finche' non ottiene un successo:
#
#     while tasks:
#         done, tasks = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
#         for task in done:
#             if task.exception() is None:      # interroga senza risollevare
#                 return task.result()
#     raise RuntimeError("nessun provider ha risposto")
#
# `task.exception()` INTERROGA una task finita e restituisce None se e' andata
# bene; `task.result()` invece RISOLLEVA. E' la differenza da tenere a mente.
#
# Altri due dettagli dello stesso errore:
#   - `done` e' un SET: `done.pop()` prende un elemento arbitrario. Se due task
#     finissero nello stesso giro del loop ne conterrebbe due.
#   - la pulizia (cancel + await) va in un `finally`, altrimenti se il corpo
#     solleva le task pendenti restano vive ("Task was destroyed but it is
#     pending!") e continuano a girare.
#
#
# ---- 2) gather(*as_completed(...)) annulla as_completed (es_19) ----
#
#     return await asyncio.gather(*asyncio.as_completed(tasks))   # ❌
#
# as_completed produce awaitable NELL'ORDINE DI COMPLETAMENTO, e il suo unico
# scopo e' far processare i risultati mano a mano che arrivano. Passandoli
# tutti a gather aspetto comunque che finiscano TUTTI prima di avere qualsiasi
# cosa: butto via il vantaggio e pago solo l'indirezione.
#
#     results = []
#     for completed in asyncio.as_completed(tasks):
#         results.append(await completed)      # ✅ arrivano via via
#     return results
#
# Da ricordare per scegliere:
#   gather        -> risultati NELL'ORDINE DEGLI ARGOMENTI, tutti insieme alla fine
#   as_completed  -> risultati NELL'ORDINE DI COMPLETAMENTO, uno alla volta
#   wait          -> (done, pending), non solleva, non cancella
#
# E' anche il motivo per cui gather soddisfa "l'ordine e' preservato" senza che
# io faccia niente — ma quell'ordine dipende da gather: se un giorno passo ad
# as_completed si rompe senza che nessun test lo segnali.
