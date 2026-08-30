"""
15 - Timeout e cancellazione

IN DUE RIGHE
Cancellare una task in python non la uccide: le fa SOLLEVARE un
CancelledError nel punto esatto in cui era sospesa. La task se ne
accorge, puo' fare pulizia, e poi muore. In js non esiste niente del
genere (una Promise non si annulla), quindi e' tutto territorio nuovo.

E' l'argomento piu' importante tra quelli "avanzati": senza timeout, una
chiamata di rete che non risponde tiene la tua task appesa per sempre.


=====================  COME FUNZIONA cancel()  =====================

    task.cancel()

Non interrompe niente all'istante: mette una richiesta in coda. Al
prossimo giro del loop, nel punto dove la task e' sospesa (dentro un
`await`), viene sollevata CancelledError. Da li' l'eccezione risale
normalmente: i `finally` vengono eseguiti, i `async with` chiudono.

Conseguenza: una task senza `await` non e' cancellabile. Se sta girando
un ciclo `for` da 10 secondi senza mai sospendersi, la cancellazione
resta in coda finche' non finisce (ed e' un altro motivo per non mettere
codice bloccante nel loop, file 05).

    LE DUE REGOLE D'ORO

    1) Non ingoiare mai CancelledError.
       Se la catturi per fare pulizia, devi ri-sollevarla con `raise`.
       Ingoiarla significa dire "no, io non muoio": la task resta viva e
       chi l'ha cancellata resta appeso ad aspettarla.

    2) La pulizia si mette in `finally`, non dopo l'await.
       Il codice dopo un await cancellato non viene mai eseguito.

NB: CancelledError eredita da BaseException, non da Exception. Un
`except Exception` non la intercetta, ed e' voluto: non e' un errore da
gestire, e' un segnale di controllo che deve arrivare fino in fondo.


========================  I TIMEOUT  ========================

    async with asyncio.timeout(2):      # python 3.11+, la forma moderna
        await qualcosa()
        await qualcos_altro()           # il limite vale su TUTTO il blocco

Allo scadere: la coroutine dentro viene cancellata e all'uscita del
blocco viene sollevata TimeoutError. Nota che sono due eccezioni diverse:
dentro arriva CancelledError, fuori esce TimeoutError.

    risultato = await asyncio.wait_for(qualcosa(), timeout=2)

La forma vecchia, per una singola coroutine. Fa la stessa cosa: cancella
e solleva TimeoutError. `asyncio.timeout` e' piu' flessibile perche'
copre un blocco intero e si puo' spostare in corsa (.reschedule()).

    asyncio.shield(coro)

Protegge una coroutine dalla cancellazione di chi la aspetta. Serve nel
caso raro in cui il chiamante puo' rinunciare al risultato ma il lavoro
deve comunque finire (es. hai gia' scritto sul database: annullare a
meta' sarebbe peggio che finire).
"""

import asyncio


# ============  DEMO 1: cancellare e fare pulizia  ============


async def scarica_file(nome: str):
    """
    Il `finally` e' il posto giusto per chiudere connessioni, file,
    transazioni: viene eseguito sia se la task finisce bene, sia se
    viene cancellata a meta'.
    """
    print(f"[{nome}] apro la connessione")
    try:
        await asyncio.sleep(5)
        print(f"[{nome}] scaricato")  # non verra' mai stampato
        return "ok"
    except asyncio.CancelledError:
        print(f"[{nome}] cancellato: annullo il download parziale")
        raise  # OBBLIGATORIO: senza questo la task rifiuta di morire
    finally:
        print(f"[{nome}] chiudo la connessione")


async def demo_cancel():
    print("=== demo 1: cancel() e pulizia ===")

    task = asyncio.create_task(scarica_file("file.zip"))
    await asyncio.sleep(0.5)  # lascia il tempo alla task di partire

    task.cancel()

    # `await task` sulla task cancellata ri-solleva CancelledError qui:
    # va catturata, altrimenti muore anche demo_cancel.
    try:
        await task
    except asyncio.CancelledError:
        print("confermato: la task e' stata cancellata")

    print(f"task.cancelled() = {task.cancelled()}")


# ============  DEMO 2: timeout  ============


async def operazione_lenta(secondi: float):
    await asyncio.sleep(secondi)
    return f"finita dopo {secondi}s"


async def demo_timeout():
    print("\n=== demo 2: timeout ===")

    # Entro il limite: nessun problema.
    async with asyncio.timeout(2):
        print(await operazione_lenta(0.5))

    # Oltre il limite: la coroutine viene cancellata, esce TimeoutError.
    try:
        async with asyncio.timeout(1):
            print(await operazione_lenta(5))
    except TimeoutError:
        print("timeout scaduto: l'operazione e' stata cancellata")

    # Il limite vale sul BLOCCO intero, non sulla singola await:
    # tre operazioni da 0.5s dentro un timeout da 1s non ce la fanno.
    try:
        async with asyncio.timeout(1):
            await operazione_lenta(0.5)
            await operazione_lenta(0.5)
            await operazione_lenta(0.5)
    except TimeoutError:
        print("timeout sul blocco: il budget e' complessivo")

    # Forma vecchia, equivalente per una singola coroutine.
    try:
        await asyncio.wait_for(operazione_lenta(5), timeout=1)
    except TimeoutError:
        print("wait_for: stesso risultato")


# ============  DEMO 3: shield  ============


async def scrittura_critica():
    """Una volta partita deve arrivare in fondo, costi quel che costi."""
    try:
        await asyncio.sleep(2)
        print("[critica] scrittura completata davvero")
    except asyncio.CancelledError:
        print("[critica] NON dovrebbe succedere")
        raise


async def demo_shield():
    print("\n=== demo 3: shield ===")

    task = asyncio.create_task(scrittura_critica())

    # Il chiamante rinuncia ad aspettare dopo 0.5s, ma il lavoro continua.
    try:
        await asyncio.wait_for(asyncio.shield(task), timeout=0.5)
    except TimeoutError:
        print("il chiamante ha smesso di aspettare, ma la task e' viva")

    await task  # senza questo il programma finirebbe prima della scrittura


# ============  DEMO 4: spegnimento pulito  ============


async def servizio(nome: str):
    try:
        while True:
            print(f"[{nome}] lavoro...")
            await asyncio.sleep(0.4)
    finally:
        print(f"[{nome}] spento in modo pulito")


async def demo_shutdown():
    """
    Il pattern che userai davvero in produzione: cancelli tutte le task
    residue e le aspetti, cosi' i loro `finally` fanno in tempo a girare.
    Senza il gather finale il processo morirebbe prima della pulizia.
    """
    print("\n=== demo 4: spegnimento pulito di piu' task ===")

    tasks = [asyncio.create_task(servizio(f"servizio {i}")) for i in range(2)]
    await asyncio.sleep(1)

    for task in tasks:
        task.cancel()

    # return_exceptions=True per non far esplodere il gather con i
    # CancelledError che si aspetta di ricevere.
    await asyncio.gather(*tasks, return_exceptions=True)
    print("tutti fermi")


async def main():
    await demo_cancel()
    await demo_timeout()
    await demo_shield()
    await demo_shutdown()


asyncio.run(main())


# ############################################################
# --- da es_12, es_14, es_19 --- Timeout e cancellazione alla prova
# ############################################################
#
# IN DUE RIGHE
# Le regole d'oro qui sopra le ho applicate bene; quello che non sapevo e'
# DOVE mettere le cose: l'ordine dei context manager, il `finally` per la
# pulizia, e il fatto che shield lascia la task viva ma senza nessuno che la
# aspetti.
#
#
# ==============  1. L'ORDINE DEI CONTEXT MANAGER (es_19)  ==============
#
#     async with semaphore, asyncio.timeout(per_doc_timeout):
#         return await fetch(doc_id)
#
# SEMAFORO FUORI, TIMEOUT DENTRO. Se li invertissi, il tempo passato ad
# ASPETTARE IL PROPRIO TURNO consumerebbe il budget del documento: con molti
# task in coda, quelli in fondo scadrebbero SENZA AVER MAI PROVATO a fare il
# lavoro. Il timeout deve misurare il download, non l'attesa del turno.
#
# (Due context manager su una riga sola si leggono meglio di due `async with`
# annidati, ed e' esattamente la stessa cosa.)
#
#
# ==============  2. LA PULIZIA VA IN UN `finally` (es_12)  ==============
#
#     tasks = {asyncio.create_task(call(p)) for call in calls}
#     try:
#         ...                                  # il corpo puo' sollevare
#     finally:
#         for task in tasks:
#             task.cancel()
#         await asyncio.gather(*tasks, return_exceptions=True)
#
# Se la cancellazione sta solo sul cammino normale e il corpo solleva, le task
# pendenti restano VIVE: il loop stampa "Task was destroyed but it is pending!"
# e, peggio, quelle chiamate continuano a girare.
#
# E `await gather(...)` DOPO i cancel() non e' opzionale: `cancel()` non
# cancella, CHIEDE di cancellare. Senza attenderle, i loro `finally` non fanno
# in tempo a girare e le risorse restano aperte.
# Prova eseguibile: exercises/es_14_timeout_cancel/playground_cancellazione.py
#
#
# ==============  3. LA RISORSA SI APRE PRIMA DEL `try` (es_14)  ==============
#
#     connection.open()          # <- FUORI
#     try:
#         await asyncio.sleep(delay)
#         return "downloaded"
#     finally:
#         connection.close()
#
# Se `open()` fallisse e stesse dentro il try, il finally chiamerebbe `close()`
# su una connessione mai aperta. Nel try ci va solo cio' che il finally deve
# poter COMPENSARE.
#
# Il resto funziona da solo: la CancelledError viene iniettata nel punto di
# sospensione, risale come una normale eccezione e fa girare il finally. Non
# serve catturarla per pulire: serve solo NON catturarla.
#
#
# ==============  4. shield: la task vive, ma nessuno la aspetta (es_18)  ======
#
#     await asyncio.wait_for(asyncio.shield(task), timeout=patience)
#
# `wait_for` allo scadere CANCELLA cio' che sta aspettando. `shield` gli mette
# davanti un guscio (un future intermedio) che assorbe la cancellazione senza
# propagarla alla task vera: wait_for cancella il guscio e se ne va, la task
# dentro continua ignara.
#
# IL COROLLARIO DA RICORDARE IN PRODUZIONE: la task sopravvive MA NESSUNO LA
# STA PIU' ASPETTANDO. Se poi fallisce, la sua eccezione resta li' senza che
# nessuno la raccolga, e alla chiusura del loop compare
# "Task exception was never retrieved". A una task shieldata si attacca sempre
# un task.add_done_callback(...) che almeno logga l'esito, altrimenti ho creato
# un pezzo di lavoro che puo' fallire in silenzio.
#
#
# ==============  5. wait_for vs asyncio.timeout  ==============
#
#     asyncio.wait_for(coro, timeout)     # UNA singola attesa
#     async with asyncio.timeout(t):      # UN INTERO BLOCCO, per quanto complesso
#
# La seconda e' componibile e annidabile, ed e' l'API su cui asyncio sta
# convergendo dalla 3.11. Il vantaggio concreto (es_14): con piu' step in
# sequenza dentro un budget COMPLESSIVO, con wait_for dovrei calcolare a mano
# il tempo residuo prima di ogni step — un `budget - trascorso` che e' fonte
# di errori classici. Il context manager tiene il conto da solo.
#
# NB: quando il blocco scade, asyncio CANCELLA la coroutine interna. Quindi
# dentro arriva una CancelledError, che diventa TimeoutError solo al confine
# del context manager. Conseguenza pratica: se la coroutine catturasse
# CancelledError senza rilanciarla, IL TIMEOUT NON FUNZIONEREBBE.
#
#
# ==============  6. FIRST_COMPLETED include chi finisce male (es_12)  ========
#
# In asyncio finire con un'eccezione E' un modo di finire: un provider giu' che
# fallisce in un millisecondo batte sempre un provider sano che risponde in
# 200ms. Il dettaglio sta in 17_as_completed_e_wait.py.
