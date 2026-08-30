"""
12 - Semaphore: quante coroutine possono stare dentro contemporaneamente

IN UNA FRASE
Un Semaphore e' un parcheggio con N posti. Chi arriva e trova posto
entra, chi arriva e lo trova pieno aspetta che qualcuno esca.
Un Lock e' esattamente questo con N = 1.

    asyncio.Semaphore(1)  ~=  asyncio.Lock()


==================  A COSA SERVE DAVVERO  ==================

Il Lock protegge la CORRETTEZZA (nessuno deve toccare il dato mentre lo
tocco io). Il Semaphore non protegge niente: serve a mettere un TETTO
alla concorrenza. E' un limitatore, non una guardia.

Casi reali, tutti dello stesso tipo "non esagerare":
  - scaricare 500 immagini ma con max 10 richieste HTTP in volo, per non
    farsi bannare dal server e non saturare la banda;
  - un pool di connessioni al database: 20 connessioni disponibili, la
    21esima query aspetta;
  - rispettare il rate limit di un'API a pagamento.

Senza semaforo, `gather` su 500 URL apre 500 connessioni tutte insieme:
il server risponde 429, la rete si intasa, e paradossalmente ci metti di
piu' che facendone 10 per volta.

E' esattamente cio' che fa DOWNLOAD_LIMIT in real_world_example_async_v3.


======================  IL CONTATORE  ======================

Il semaforo e' un contatore interno che parte da N:
    `async with semaphore` (acquire) -> se il contatore e' > 0 lo
        decrementa ed entra; se e' 0 sospende in coda.
    uscita dal blocco (release)      -> incrementa il contatore e
        risveglia il primo della coda.

    sem = asyncio.Semaphore(2)
    async with sem:      # forma consigliata
        ...

    # equivalente esplicito
    await sem.acquire()
    try:
        ...
    finally:
        sem.release()

DETTAGLIO CHE SORPRENDE: release() puo' essere chiamata anche da chi non
ha mai fatto acquire, e il contatore puo' superare il valore iniziale.
Se ti sfugge un release di troppo, il limite si allarga in silenzio.
Per questo esiste asyncio.BoundedSemaphore, identico ma che solleva
ValueError se il contatore supera il valore iniziale: se non hai un
motivo specifico per volere il comportamento libero, usa quello.


COME SCEGLIERE N
  - richieste HTTP verso lo stesso host: 5-20 (guarda il rate limit
    dichiarato dall'API, se c'e');
  - lavoro CPU nei processi: os.cpu_count(), un worker per core (file 06);
  - connessioni al DB: la dimensione del pool lato server.
Numeri piu' alti non sono automaticamente piu' veloci: oltre il punto in
cui saturi la risorsa, aggiungere concorrenza peggiora i tempi.
"""

import asyncio
from asyncio import Semaphore


async def acces_resource(semaphore: Semaphore, resource_id: int):
    async with semaphore:
        print(f"Accessing resource {resource_id}")
        await asyncio.sleep(1)
        print(f"Releasing resource {resource_id}")


async def demo_base():
    """
    5 coroutine, 2 posti. L'output arriva a ondate di 2 (l'ultima di 1),
    una ondata al secondo: 0 e 1 entrano subito, 2 e 3 quando i primi
    escono, 4 per ultima. Totale ~3s invece di ~1s.
    """
    print("--- demo 1: 5 coroutine, 2 posti ---")
    semaphore = asyncio.Semaphore(2)
    await asyncio.gather(*(acces_resource(semaphore, i) for i in range(5)))


# ============  DEMO 2: perche' un tetto conviene  ============


richieste_in_volo = 0
picco_richieste = 0


async def finta_chiamata_http(url_id: int, semaphore: Semaphore | None = None):
    """
    Simula una richiesta di rete tenendo il conto di quante ne sono
    attive nello stesso momento, per rendere visibile l'effetto del
    semaforo sul picco di concorrenza.
    """
    async def lavoro():
        global richieste_in_volo, picco_richieste

        richieste_in_volo += 1
        picco_richieste = max(picco_richieste, richieste_in_volo)
        await asyncio.sleep(0.2)
        richieste_in_volo -= 1

    if semaphore is None:
        await lavoro()
        return

    async with semaphore:
        await lavoro()


async def demo_tetto_concorrenza():
    global picco_richieste

    print("--- demo 2: picco di richieste simultanee ---")

    picco_richieste = 0
    await asyncio.gather(*(finta_chiamata_http(i) for i in range(50)))
    print(f"senza semaforo -> picco: {picco_richieste} richieste insieme")

    picco_richieste = 0
    semaphore = asyncio.Semaphore(5)
    await asyncio.gather(*(finta_chiamata_http(i, semaphore) for i in range(50)))
    print(f"con Semaphore(5) -> picco: {picco_richieste} richieste insieme")


async def main():
    await demo_base()
    await demo_tetto_concorrenza()


asyncio.run(main())


# ============================================================
# --- da es_15 e es_19 ---
# QUANDO SERVE BoundedSemaphore, E DOVE SI MISURA IL PICCO
# ============================================================
#
# Con `async with` il rilascio e' SEMPRE bilanciato, quindi un Semaphore
# normale basta. BoundedSemaphore serve quando acquisisco e rilascio A MANO:
# un Semaphore normale rilasciato piu' volte del dovuto AUMENTA
# PERMANENTEMENTE il limite, in silenzio — bug orribile da diagnosticare,
# perche' il sintomo (troppa concorrenza) compare lontano dalla causa.
# BoundedSemaphore invece solleva ValueError sul rilascio di troppo.
#
#
# ---- Dove si misura il picco (es_15) ----
#
#     async with semaphore:
#         in_flight += 1
#         peak = max(peak, in_flight)     # <- DENTRO il semaforo
#         try:
#             return await job()
#         finally:
#             in_flight -= 1              # <- nel finally, sempre
#
# Dentro il semaforo conto le coroutine ATTIVE; fuori conterei quelle IN
# ATTESA, che e' un numero diverso e inutile.
#
# E il decremento va nel `finally`: se il job solleva, il contatore resta
# gonfiato per sempre e le misure successive riportano un picco piu' alto di
# quello reale. Il permesso del SEMAFORO invece viene rilasciato correttamente
# senza che ci pensi io, perche' `async with` ha il suo finally dentro: e' il
# contatore scritto a mano a non avere quella protezione.
#
#
# ---- Due limitatori per due risorse diverse (es_19) ----
#
# In una pipeline reale i limiti non sono uno solo, e hanno logiche OPPOSTE:
#
#     max_downloads -> quanto regge il SERVER REMOTO
#     cpu_workers   -> quanti CORE ha la MIA macchina
#
# Sono numeri che non hanno niente a che vedere l'uno con l'altro, e vanno
# tenuti separati anche quando per caso coincidono.
