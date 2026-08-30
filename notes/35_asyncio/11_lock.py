"""
11 - Lock: garantire che un blocco di codice non venga interrotto a meta'

IN UNA FRASE
Un Lock e' la chiave del bagno di un ufficio: ce n'e' una sola, chi la
prende entra, gli altri aspettano fuori in fila. Quando esce, la chiave
passa al primo della fila.


===========  "MA ASYNCIO NON E' SINGLE-THREAD? A CHE SERVE?"  ===========

E' la domanda giusta, ed e' il motivo per cui il lock in asyncio confonde.
In js non ti e' mai servito, e la ragione e' la stessa: un solo thread.

Il punto e' che single-thread garantisce solo che due righe di codice non
vengano eseguite nello stesso istante. NON garantisce che una sequenza di
righe venga eseguita tutta di fila. Ogni `await` e' un punto di uscita:
li' la tua coroutine si ferma, il loop fa girare qualcun altro, e quando
torni il mondo puo' essere cambiato sotto i tuoi piedi.

    saldo = 100                  # <- stato condiviso

    attuale = saldo              # leggo 100
    await banca.verifica()       # <- QUI mi fermo, entrano altre 4 coroutine
                                 #    che leggono anche loro 100
    saldo = attuale - 10         # scrivo 90, basandomi su un dato vecchio

Cinque prelievi da 10 su un saldo di 100 dovrebbero lasciare 50.
Ne lasciano 90, perche' hanno letto tutte lo stesso valore iniziale.
E' una race condition, e succede anche con un thread solo.

REGOLA
Ti serve un lock quando: leggi uno stato condiviso, fai un await, e poi
scrivi quello stesso stato in base a cio' che avevi letto.
Se tra la lettura e la scrittura NON c'e' nessun await, in asyncio il
lock e' inutile: nessuno puo' interromperti.

(Questo vale per asyncio.Lock, che protegge le coroutine dello stesso
loop. Per i thread veri serve threading.Lock: sono oggetti diversi e non
intercambiabili. asyncio.Lock non e' thread-safe.)


===========================  L'API  ===========================

    lock = asyncio.Lock()

    async with lock:      # forma consigliata: rilascia anche se sollevi
        ...               # un'eccezione dentro il blocco

    # equivalente esplicito, piu' facile da sbagliare:
    await lock.acquire()
    try:
        ...
    finally:
        lock.release()

`await lock.acquire()` sospende finche' il lock non e' libero. La coda e'
FIFO: chi arriva prima entra prima, nessuno resta fuori all'infinito.

Il codice dentro il lock si chiama SEZIONE CRITICA. Tienila piu' corta
possibile: finche' sei dentro, tutti gli altri aspettano, e stai
serializzando un programma nato per essere concorrente. Se dentro al lock
ci metti una chiamata di rete lenta, hai buttato via la concorrenza.

ATTENZIONE AL DEADLOCK: asyncio.Lock non e' rientrante. Se dentro un
`async with lock` chiami una funzione che fa di nuovo `async with lock`,
resti bloccato per sempre, in attesa di te stesso.
"""

import asyncio

# ============  DEMO 1: la race condition (senza lock)  ============

saldo_senza_lock = 100


async def preleva_senza_lock(importo: int):
    global saldo_senza_lock

    attuale = saldo_senza_lock          # 1. leggo
    await asyncio.sleep(0.01)           # 2. cedo il controllo: entrano gli altri
    saldo_senza_lock = attuale - importo  # 3. scrivo un valore ormai vecchio


async def demo_race_condition():
    print("--- demo 1: senza lock ---")
    await asyncio.gather(*(preleva_senza_lock(10) for _ in range(5)))
    print(f"saldo atteso: 50 | saldo reale: {saldo_senza_lock}")


# ============  DEMO 2: la stessa cosa con il lock  ============

saldo_con_lock = 100
lock_saldo = asyncio.Lock()


async def preleva_con_lock(importo: int):
    global saldo_con_lock

    # Nessun'altra coroutine puo' entrare qui dentro finche' non esco,
    # nemmeno durante l'await: le sequenze leggi-modifica-scrivi non si
    # sovrappongono piu'.
    async with lock_saldo:
        attuale = saldo_con_lock
        await asyncio.sleep(0.01)
        saldo_con_lock = attuale - importo


async def demo_con_lock():
    print("--- demo 2: con lock ---")
    await asyncio.gather(*(preleva_con_lock(10) for _ in range(5)))
    print(f"saldo atteso: 50 | saldo reale: {saldo_con_lock}")


# ============  DEMO 3: vedere la fila  ============

shared_resource = 0
lock = asyncio.Lock()


async def modify_shared_resource(worker_id: int):
    global shared_resource

    print(f"[{worker_id}] in attesa del lock")
    async with lock:
        print(f"[{worker_id}] entrato. Risorsa prima: {shared_resource}", flush=True)
        shared_resource += 1
        await asyncio.sleep(1)
        print(f"[{worker_id}] esco.    Risorsa dopo:  {shared_resource}", flush=True)


async def demo_fila():
    """
    Le 5 "in attesa del lock" vengono stampate tutte subito (le coroutine
    partono insieme), poi gli ingressi avvengono uno per volta, in ordine
    di arrivo, a un secondo di distanza l'uno dall'altro.
    """
    print("--- demo 3: la fila davanti al lock ---")
    await asyncio.gather(*(modify_shared_resource(i) for i in range(5)))


async def main():
    await demo_race_condition()
    await demo_con_lock()
    await demo_fila()


asyncio.run(main())
