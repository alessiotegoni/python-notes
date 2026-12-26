"""
08 - gather e la gestione degli errori (Promise.all vs Promise.allSettled)

asyncio.gather ha due comportamenti a seconda di return_exceptions.

1) return_exceptions=False (default) -> come Promise.all:
   la prima eccezione viene rilanciata subito al chiamante.
   DIFFERENZA con js: le altre coroutine NON vengono cancellate,
   continuano a girare in background anche dopo che gather ha
   rilanciato l'errore. E' la trappola principale di gather.

2) return_exceptions=True -> come Promise.allSettled:
   gather non solleva mai nulla e restituisce una lista dove ogni
   elemento e' il valore di ritorno OPPURE l'oggetto eccezione.
   Non c'e' un wrapper {status, value} come in js: il check si fa
   a mano con isinstance(result, Exception).

In entrambi i casi l'ordine dei risultati rispetta l'ordine degli
argomenti passati a gather, non l'ordine di completamento.

Se il comportamento che vuoi e' "se una fallisce annulla tutto",
gather non e' lo strumento giusto: usa TaskGroup (file 09).
"""

import asyncio


async def worker(name: str, delay: int, fail: bool = False):
    await asyncio.sleep(delay)
    if fail:
        raise ValueError(f"{name} e' fallito")
    print(f"[08_gather_errori] {name} ha finito dopo {delay}s")
    return f"{name} ok"


async def gather_senza_return_exceptions():
    """
    Dimostra che gather NON cancella le coroutine rimaste in sospeso:
    "rotto" fallisce a 2s e l'eccezione arriva subito al chiamante, ma
    "lento" continua a girare e stampa il suo messaggio a 4s.
    """
    print("--- gather senza return_exceptions ---")

    try:
        await asyncio.gather(
            worker("veloce", 1),
            worker("rotto", 2, fail=True),
            worker("lento", 4),
        )
    except ValueError as e:
        print(f"[08_gather_errori] gather ha rilanciato: {e}")

    # Senza questa attesa il loop si chiuderebbe con "lento" ancora
    # pendente e python stamperebbe un warning "Task was destroyed
    # but it is pending!".
    await asyncio.sleep(3)
    print("--- fine ---")


async def gather_con_return_exceptions():
    """
    Con return_exceptions=True nessuna eccezione viene sollevata:
    le eccezioni finiscono nella lista dei risultati, in posizione.
    """
    print("--- gather con return_exceptions=True ---")

    results = await asyncio.gather(
        worker("veloce", 1),
        worker("rotto", 2, fail=True),
        worker("lento", 3),
        return_exceptions=True,
    )

    for result in results:
        if isinstance(result, Exception):
            # !r usa repr() invece di str(): stampa ValueError('...')
            # invece del solo messaggio, cosi' si vede anche il tipo.
            print(f"[08_gather_errori] fallita: {result!r}")
        else:
            print(f"[08_gather_errori] ok: {result}")


async def main():
    await gather_senza_return_exceptions()
    await gather_con_return_exceptions()


asyncio.run(main())


# ============================================================
# --- da es_12, es_13, es_16 ---
# return_exceptions=True: GIUSTO E SBAGLIATO NELLO STESSO PROGETTO
# ============================================================
#
# IN DUE RIGHE
# Lo stesso parametro e' indispensabile in un posto e dannoso in un altro.
# La differenza non e' stilistica: dipende se le eccezioni che arrivano sono
# ATTESE o no.
#
#
# ---- GIUSTO 1: raccogliere gli esiti senza fermarsi (es_13) ----
#
#     results = await asyncio.gather(*jobs, return_exceptions=True)
#
# Qui e' IL concetto della funzione: senza, gather propagherebbe il primo
# errore e i risultati di tutti gli altri job andrebbero persi.
#
#
# ---- GIUSTO 2: dopo un cancel() (es_12, es_14, es_16) ----
#
#     for task in pending:
#         task.cancel()
#     await asyncio.gather(*pending, return_exceptions=True)
#
# Le eccezioni che mi aspetto qui sono proprio le CancelledError: non voglio
# che la pulizia esploda per quelle.
#
#
# ---- SBAGLIATO 1: dichiara un'intenzione che non mantiene (es_12) ----
#
#     await asyncio.gather(*tasks, return_exceptions=True)   # <- risultato buttato
#     return [task.result() for task in tasks]               # <- risolleva!
#
# L'effetto netto e' identico a return_exceptions=False (la prima eccezione
# esce comunque), ma chi legge capisce "qui gli errori vengono raccolti e
# gestiti", e non e' cosi'.
#
#
# ---- SBAGLIATO 2: maschera un guasto vero (es_16) ----
#
#     await asyncio.gather(producer(), consumer(), return_exceptions=True)
#
# Se il consumer muore, gather mi restituisce l'eccezione come valore e io la
# butto via, restituendo un risultato incompleto senza segnalare niente.
#
#
# ---- Il controllo del tipo ----
#
#     isinstance(r, Exception)        # NON cattura CancelledError
#     isinstance(r, BaseException)    # <- questo si'
#
# Da python 3.8 CancelledError eredita da BaseException, e gather con
# return_exceptions=True puo' restituirmene una fra i risultati.
