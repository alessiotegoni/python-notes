"""
00 - Che cos'e' l'event loop (e dove vivono processi, thread e coroutine)

LA RISPOSTA IN DUE RIGHE
L'event loop NON e' un thread e NON e' un processo. E' un OGGETTO python
normale, con dentro un `while` che gira. Come ogni codice python, quel
while viene eseguito da un thread: di solito il thread principale del
processo che hai avviato con `python script.py`.

    processo  -> la casa            (memoria propria)
    thread    -> la persona         (esegue le istruzioni)
    event loop-> la lista di cose da fare che la persona consulta
    coroutine -> una singola voce di quella lista

Una lista della spesa non fa la spesa da sola: serve qualcuno che la
legga. L'event loop e' la lista, il thread e' quello che la legge.


=================  LA SPIEGAZIONE PER UN BAMBINO  =================

Immagina UN cuoco in una cucina (un thread solo).
Ha tre pentole sul fuoco (tre coroutine).

  - Mette l'acqua per la pasta e mentre bolle NON resta a guardarla:
    va a tagliare le verdure.
  - Quando l'acqua bolle, torna alla pentola.
  - Intanto il forno cuoce da solo.

Il cuoco fa una cosa alla volta, sempre. Ma non e' mai fermo, perche'
quando una pentola deve solo "aspettare", lui va a fare altro.
Questo e' asyncio: un solo cuoco, tanti lavori in corso.

  `await`         = "avvisami quando l'acqua bolle", e intanto vado
  `time.sleep(5)` = il cuoco si siede e fissa la pentola per 5 minuti:
                    la cucina intera si ferma (file 05)
  to_thread       = assumi un secondo cuoco (stesso ristorante/processo)
  ProcessPool     = apri un secondo ristorante con la sua cucina

E chi controlla se l'acqua bolle mentre il cuoco taglia le verdure?
Nessuno "controlla" di continuo: e' il SISTEMA OPERATIVO che avvisa.
Il loop, quando non ha niente da fare, si mette in attesa con una
chiamata di sistema (select/epoll/IOCP) che dice: "svegliami quando su
uno di questi 200 socket arrivano dati, o tra 0,5 secondi". Per questo
10.000 connessioni in attesa non costano nulla: non c'e' nessun ciclo
che le interroga una per una.


==================  IL CICLO, IN 4 PASSI  ==================

`loop.run_forever()` e' letteralmente questo:

    while True:
        1. guarda l'orologio: quali timer sono scaduti? -> mettili tra i "pronti"
        2. chiedi al sistema operativo: su quali socket sono arrivati dati?
           -> metti le relative callback tra i "pronti"
        3. esegui una per una TUTTE le callback pronte, fino in fondo
        4. se non c'e' piu' niente da fare adesso, dormi fino al
           prossimo timer o al prossimo dato in arrivo

Il punto 3 e' la ragione di tutto il file 05: il loop esegue una
callback ALLA VOLTA e non puo' interromperla. Se una callback ci mette
2 secondi, per 2 secondi i punti 1, 2 e 4 non avvengono.
La demo 2 di questo file implementa questo while a mano, in 30 righe,
senza usare asyncio.


==============  RISPOSTE ALLE DOMANDE CHE TI SEI FATTO  ==============

"L'event loop e' un thread?"
    No, e' un oggetto. Gira DENTRO un thread. `asyncio.run()` crea
    l'oggetto loop e lo fa girare nel thread che ha chiamato run().

"Di che processo?"
    Del processo che stai eseguendo, quello di `python script.py`.
    Ce n'e' uno solo, a meno che tu non usi ProcessPoolExecutor.

"Se creo dei thread, su che processo vivono?"
    Sullo stesso, sempre. Un thread non puo' esistere fuori da un
    processo, e nasce dentro quello che lo ha creato. La demo 1 lo
    dimostra: os.getpid() e' identico per il thread principale e per i
    thread di to_thread, e cambia SOLO per i processi del pool.

"Quanti event loop posso avere?"
    Uno per thread al massimo, e uno alla volta. Due thread possono
    avere due loop indipendenti (demo 3), ma un oggetto asyncio
    (Task, Lock, Future) appartiene al loop in cui e' nato e non si
    puo' usare da un altro thread: da li' si passa solo per
    loop.call_soon_threadsafe (file 10).

"Un processo puo' esistere senza thread?"
    No. Ogni processo ha almeno un thread, quello principale. Quando
    lanci python hai gia': 1 processo + 1 thread. asyncio non ne
    aggiunge nessuno, aggiunge solo l'oggetto loop.
"""

import asyncio
import os
import threading
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from heapq import heappop, heappush
from itertools import count


def dove_sono(etichetta: str) -> str:
    """
    Fotografia di "dove" sta girando questo codice: quale processo e
    quale thread. E' l'unico modo di vedere davvero cosa succede
    sotto le quinte, senza strumenti esterni.
    """
    t = threading.current_thread()
    return f"{etichetta:<24} pid={os.getpid():<6} thread={t.name:<16} tid={threading.get_ident()}"


# ============  DEMO 1: chi gira dove  ============


def lavoro_sincrono(etichetta: str) -> str:
    time.sleep(0.2)
    return dove_sono(etichetta)


async def coroutine_qualunque(nome: str):
    print(dove_sono(f"coroutine {nome}"))
    await asyncio.sleep(0.1)
    print(dove_sono(f"coroutine {nome} (dopo await)"))


async def demo_chi_gira_dove():
    """
    Stampa processo e thread da quattro posti diversi. Guarda le colonne:
      - pid IDENTICO ovunque tranne che nei processi del pool;
      - tid identico per main e per TUTTE le coroutine (un cuoco solo);
      - tid diverso per i thread di to_thread (stesso processo, altre persone).
    """
    print("=== DEMO 1: chi gira dove ===")
    print(dove_sono("main (event loop)"))

    await asyncio.gather(coroutine_qualunque("A"), coroutine_qualunque("B"))

    # Stesso processo, thread diversi.
    righe = await asyncio.gather(
        asyncio.to_thread(lavoro_sincrono, "to_thread 1"),
        asyncio.to_thread(lavoro_sincrono, "to_thread 2"),
    )
    for riga in righe:
        print(riga)

    # Processi diversi: cambia il pid, e ognuno ha il suo thread principale.
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=2) as executor:
        righe = await asyncio.gather(
            loop.run_in_executor(executor, lavoro_sincrono, "processo figlio 1"),
            loop.run_in_executor(executor, lavoro_sincrono, "processo figlio 2"),
        )
    for riga in righe:
        print(riga)

    # Quanti thread ha in tutto questo processo? Il principale, quelli
    # creati da to_thread (che restano vivi nel pool) e poco altro.
    print(f"\nthread vivi in questo processo: {threading.active_count()}")
    for t in threading.enumerate():
        print(f"  - {t.name}")


# ============  DEMO 2: un event loop scritto a mano  ============


class MiniLoop:
    """
    Un event loop giocattolo in 30 righe, senza asyncio e senza magia.
    Serve a vedere che il "loop" e' davvero solo un while su due liste:
      - `pronti`: callback da eseguire adesso
      - `timer`:  callback da eseguire piu' tardi, ordinate per orario

    Rispetto a quello vero manca un pezzo solo, ma grosso: al posto di
    time.sleep, asyncio usa una chiamata di sistema (select/epoll/IOCP)
    che dorme finche' non arrivano dati sui socket. Il resto e' identico.
    """

    def __init__(self):
        self.pronti = deque()
        self.timer = []
        self._contatore = count()  # rompe i pareggi tra timer allo stesso orario

    def call_soon(self, callback):
        """Esegui questa callback al prossimo giro del ciclo."""
        self.pronti.append(callback)

    def call_later(self, ritardo: float, callback):
        """Esegui questa callback tra `ritardo` secondi."""
        quando = time.monotonic() + ritardo
        heappush(self.timer, (quando, next(self._contatore), callback))

    def run(self):
        while self.pronti or self.timer:
            # 1. i timer scaduti diventano "pronti"
            ora = time.monotonic()
            while self.timer and self.timer[0][0] <= ora:
                _, _, callback = heappop(self.timer)
                self.pronti.append(callback)

            # 2. esegue tutto cio' che e' pronto, UNA callback alla volta,
            #    senza poterla interrompere a meta'
            while self.pronti:
                self.pronti.popleft()()

            # 3. niente da fare adesso: dormi fino al prossimo timer
            if self.timer:
                time.sleep(max(0.0, self.timer[0][0] - time.monotonic()))


def demo_mini_loop():
    """
    Tre "coroutine" finte che si alternano su un solo thread.
    Nessuna di loro blocca le altre, esattamente come in asyncio, e il
    tutto dura ~0.3s invece di 0.6s.
    """
    print("\n=== DEMO 2: event loop fatto a mano ===")

    loop = MiniLoop()
    inizio = time.monotonic()

    def stampa(nome: str):
        print(f"  [{time.monotonic() - inizio:.2f}s] {nome}")

    # "await asyncio.sleep(0.1)" a mano: registri cosa fare dopo l'attesa.
    loop.call_soon(lambda: stampa("A: parto"))
    loop.call_later(0.1, lambda: stampa("A: sono passati 0.1s"))
    loop.call_later(0.3, lambda: stampa("A: finito"))

    loop.call_soon(lambda: stampa("B: parto"))
    loop.call_later(0.2, lambda: stampa("B: finito"))

    loop.call_soon(lambda: stampa("C: parto e finisco subito"))

    loop.run()
    print(f"  totale: {time.monotonic() - inizio:.2f}s (non 0.6s)")


# ============  DEMO 3: due event loop in due thread  ============


async def compito(nome: str):
    loop = asyncio.get_running_loop()
    print(f"  {nome}: loop={id(loop)} tid={threading.get_ident()}")
    await asyncio.sleep(0.1)


def avvia_loop_in_questo_thread(nome: str):
    """
    asyncio.run() crea un loop NUOVO e lo fa girare nel thread corrente.
    Chiamato da due thread diversi, produce due loop indipendenti che
    girano davvero nello stesso momento.
    """
    asyncio.run(compito(nome))


def demo_due_loop():
    print("\n=== DEMO 3: due event loop, due thread, stesso processo ===")
    print(f"  pid unico per tutti: {os.getpid()}")

    t1 = threading.Thread(target=avvia_loop_in_questo_thread, args=("loop nel thread 1",))
    t2 = threading.Thread(target=avvia_loop_in_questo_thread, args=("loop nel thread 2",))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    # get_running_loop() fuori da una coroutine non trova nessun loop:
    # la prova che il loop non e' una cosa globale del processo, ma
    # appartiene al thread che lo sta eseguendo.
    try:
        asyncio.get_running_loop()
    except RuntimeError as e:
        print(f"  qui nel thread principale non c'e' nessun loop: {e}")


if __name__ == "__main__":
    asyncio.run(demo_chi_gira_dove())
    demo_mini_loop()
    demo_due_loop()
