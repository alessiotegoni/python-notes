"""
14 - Il GIL: cos'e', come funziona, e cosa NON fa per te

======================  SPIEGATO A UN BAMBINO  ======================

In classe c'e' UN solo microfono (il GIL). Chi ha il microfono puo'
parlare (eseguire codice python). Gli altri bambini stanno zitti, anche
se sono venti e la classe e' grande.

Ogni tanto la maestra dice "passa il microfono": chi parla lo cede al
prossimo. Succede in due casi, e sono gli unici due:

  1) OGNI 5 MILLESIMI DI SECONDO (a turno, per non far parlare sempre lo
     stesso). E' il "switch interval", si legge con sys.getswitchinterval().

  2) QUANDO CHI PARLA DEVE ASPETTARE QUALCOSA. Se un bambino deve
     aspettare la risposta di un compagno in un'altra aula (= leggere da
     rete, disco, database, oppure time.sleep), molla subito il microfono
     invece di tenerlo occupato mentre non dice niente.

Da qui discende TUTTO:

  - Venti bambini che devono solo ASPETTARE risposte da altre aule: si
    passano il microfono in continuazione e le venti attese avvengono
    tutte insieme. I thread funzionano benissimo. (I/O-bound)

  - Venti bambini che devono FARE I CONTI a mente: hanno bisogno del
    microfono per tutto il tempo, quindi si alternano e ci mettono
    esattamente quanto uno solo che li fa tutti. I thread non servono
    a niente. (CPU-bound)

  - L'unico modo per far parlare davvero venti bambini insieme e' metterli
    in VENTI AULE DIVERSE, ognuna con il suo microfono: sono i processi.
    Il costo e' che ora non si sentono piu' tra loro (memoria separata) e
    per passarsi un foglio devono fotocopiarlo (pickle).


======================  PERCHE' ESISTE  ======================

Python conta i riferimenti a ogni oggetto per sapere quando buttarlo via
(reference counting). Se due thread modificassero quel contatore nello
stesso istante, il conteggio si romperebbe e l'interprete crasherebbe.
Il GIL e' la soluzione piu' semplice: un lucchetto solo per tutto
l'interprete, invece di un lucchetto per ogni oggetto.
Costo: niente parallelismo sul calcolo. Beneficio: interprete semplice,
veloce sul singolo thread, e librerie C facili da scrivere.

Dal 3.13 esiste una build sperimentale SENZA GIL ("free-threaded",
eseguibile `python3.14t`), che va installata a parte. La build normale,
quella che stai usando, il GIL ce l'ha: verificalo con

    python -c "import sys; print(sys._is_gil_enabled())"


==============  LA COSA CHE QUASI TUTTI SBAGLIANO  ==============

"C'e' il GIL, quindi il mio codice e' automaticamente al sicuro dalle
race condition." -> FALSO, ed e' pericoloso crederlo.

Il GIL garantisce che due thread non eseguano bytecode nello stesso
istante. NON garantisce che le tue tre righe vengano eseguite di fila:
il microfono puo' passare in mezzo, e passa SICURAMENTE se in mezzo c'e'
un'attesa di I/O. E' lo stesso identico problema del file 11, ma con i
thread al posto delle coroutine. La demo 3 lo misura: 60.000 incrementi
persi su 80.000.

    protezione tra coroutine (stesso loop) -> asyncio.Lock   (file 11)
    protezione tra thread veri             -> threading.Lock (demo 3)
    Non sono intercambiabili.
"""

import os
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor

N_LAVORI = 8
PESO = 6_000_000


def lavoro_cpu(n: int) -> int:
    """Puro calcolo: tiene il microfono occupato dall'inizio alla fine."""
    totale = 0
    for i in range(n):
        totale += i * i
    return totale


def lavoro_io(secondi: float) -> str:
    """Pura attesa: time.sleep rilascia subito il GIL."""
    time.sleep(secondi)
    return "ok"


# ============  DEMO 1: vedere il microfono che passa  ============


def traccia_due_thread(iterazioni: int, ogni: int) -> list[tuple[str, int]]:
    """
    Fa girare due thread di puro calcolo e registra chi sta eseguendo.
    Restituisce la traccia compressa in blocchi consecutivi: ogni blocco
    e' un "turno di parola", cioe' un possesso ininterrotto del GIL.
    """
    traccia: list[str] = []
    barriera = threading.Barrier(2)

    def lavoratore(nome: str):
        barriera.wait()  # partenza simultanea
        for i in range(iterazioni):
            if i % ogni == 0:
                traccia.append(nome)  # list.append e' atomico: qui va bene
            _ = i * i

    thread = [threading.Thread(target=lavoratore, args=(nome,)) for nome in ("A", "B")]
    for t in thread:
        t.start()
    for t in thread:
        t.join()

    blocchi: list[tuple[str, int]] = []
    for nome in traccia:
        if blocchi and blocchi[-1][0] == nome:
            blocchi[-1] = (nome, blocchi[-1][1] + 1)
        else:
            blocchi.append((nome, 1))
    return blocchi


def demo_passaggio_gil():
    """
    Rende visibile il microfono che passa di mano: due thread di puro
    calcolo NON si alternano a ogni istruzione, ma a turni lunghi, uno
    ogni switch interval. Abbassando l'intervallo i turni si moltiplicano
    e si accorciano: e' la prova che e' proprio quel timer a decidere.
    """
    print("=== demo 1: il GIL passa da un thread all'altro ===")

    originale = sys.getswitchinterval()
    print(f"  switch interval di default: {originale * 1000:.1f} ms")

    blocchi = traccia_due_thread(6_000_000, 10_000)
    print(f"\n  turni di parola: {len(blocchi)}")
    print("  primi 10 turni (lunghezza = quanto ha tenuto il GIL):")
    for nome, quanti in blocchi[:10]:
        print(f"    {nome} {'#' * quanti} ({quanti} campioni)")

    # Stesso lavoro, ma con il microfono che gira dieci volte piu' spesso.
    sys.setswitchinterval(0.0005)
    blocchi_veloci = traccia_due_thread(6_000_000, 10_000)
    sys.setswitchinterval(originale)

    print(f"\n  con switch interval 0.5 ms -> {len(blocchi_veloci)} turni invece di {len(blocchi)}")
    print("  -> a turno, MAI insieme: e' il GIL che passa di mano.")
    print("     Piu' turni non vuol dire piu' veloce: il lavoro totale e' lo stesso,")
    print("     anzi ogni passaggio costa. Non toccare setswitchinterval in produzione.\n")


# ============  DEMO 2: il benchmark  ============


def misura(etichetta: str, funzione) -> float:
    inizio = time.perf_counter()
    funzione()
    durata = time.perf_counter() - inizio
    print(f"  {etichetta:<28} {durata:.2f}s")
    return durata


def demo_benchmark():
    """
    I numeri che rendono la regola ovvia:
      CPU-bound -> i thread danno ~1x (inutili), i processi fino a N core
      I/O-bound -> i thread danno ~Nx
    """
    core = os.cpu_count()
    print(f"=== demo 2: benchmark ({core} core disponibili) ===")
    print(f"\nCPU-bound: {N_LAVORI} calcoli da {PESO:,} iterazioni")

    def sequenziale():
        for _ in range(N_LAVORI):
            lavoro_cpu(PESO)

    def con_thread():
        thread = [threading.Thread(target=lavoro_cpu, args=(PESO,)) for _ in range(N_LAVORI)]
        for t in thread:
            t.start()
        for t in thread:
            t.join()

    def con_processi():
        with ProcessPoolExecutor(max_workers=core) as executor:
            list(executor.map(lavoro_cpu, [PESO] * N_LAVORI))
    
    t_seq = misura("sequenziale", sequenziale)
    t_thread = misura("8 thread", con_thread)
    t_proc = misura("8 processi", con_processi)

    # Il tetto teorico dei processi e' min(lavori, core): il valore reale
    # e' un po' sotto, per via del costo di avvio del pool.
    tetto = min(N_LAVORI, core)
    print(f"  -> thread:   {t_seq / t_thread:.2f}x (atteso ~1x, il GIL li mette in fila)")
    print(f"  -> processi: {t_seq / t_proc:.2f}x (tetto teorico {tetto}x)")

    print(f"\nI/O-bound: {N_LAVORI} attese da 1 secondo")

    def io_sequenziale():
        for _ in range(N_LAVORI):
            lavoro_io(1)

    def io_con_thread():
        thread = [threading.Thread(target=lavoro_io, args=(1,)) for _ in range(N_LAVORI)]
        for t in thread:
            t.start()
        for t in thread:
            t.join()

    t_io_seq = misura("sequenziale", io_sequenziale)
    t_io_thread = misura("8 thread", io_con_thread)
    print(f"  -> thread: {t_io_seq / t_io_thread:.2f}x (atteso ~{N_LAVORI}x, aspettano insieme)\n")


# ============  DEMO 3: il GIL non ti protegge  ============

contatore = 0


def incrementa_senza_lock(quante_volte: int, barriera: threading.Barrier):
    """
    Legge, aspetta, scrive: e' la stessa struttura del file 11, ma tra
    thread veri. Il time.sleep(0) rilascia il GIL di proposito, cioe'
    fa esattamente cio' che farebbe una qualsiasi lettura da rete o da
    disco nel mezzo della tua funzione.
    """
    global contatore
    barriera.wait()
    for _ in range(quante_volte):
        valore = contatore
        time.sleep(0)
        contatore = valore + 1


def incrementa_con_lock(quante_volte: int, barriera: threading.Barrier, lock: threading.Lock):
    global contatore
    barriera.wait()
    for _ in range(quante_volte):
        with lock:
            valore = contatore
            time.sleep(0)
            contatore = valore + 1


def esegui_thread(funzione, quanti: int, *extra):
    barriera = threading.Barrier(quanti)
    thread = [threading.Thread(target=funzione, args=(20_000, barriera, *extra)) for _ in range(quanti)]
    for t in thread:
        t.start()
    for t in thread:
        t.join()


def demo_gil_non_protegge():
    global contatore

    print("=== demo 3: il GIL NON e' un lock sui tuoi dati ===")
    atteso = 4 * 20_000

    contatore = 0
    esegui_thread(incrementa_senza_lock, 4)
    print(f"  senza threading.Lock -> atteso {atteso}, reale {contatore}, persi {atteso - contatore}")

    contatore = 0
    esegui_thread(incrementa_con_lock, 4, threading.Lock())
    print(f"  con threading.Lock   -> atteso {atteso}, reale {contatore}")
    print("\n  -> il GIL rende atomica la singola istruzione, non la tua logica.")


if __name__ == "__main__":
    demo_passaggio_gil()
    demo_benchmark()
    demo_gil_non_protegge()


# ============================================================
# --- da es_09 e es_17 ---
# `if __name__ == "__main__"` E' OBBLIGATORIO CON I PROCESSI
# ============================================================
#
# IN DUE RIGHE
# Su Windows e macOS i processi figli si creano con `spawn`, e il figlio
# REIMPORTA IL MODULO PRINCIPALE. Se quel modulo esegue codice a livello
# globale, il figlio lo riesegue — e crea altri figli, che ne creano altri,
# finche' il sistema non si arrende.
#
#     if __name__ == "__main__":       # <- non e' una convenzione estetica
#         asyncio.run(main())
#
# La guardia esiste perche' nel figlio `__name__` NON vale "__main__": vale il
# nome del modulo. Quindi il codice sotto la guardia gira solo nel processo
# padre, mentre le definizioni di funzioni e classi (che al figlio servono)
# vengono comunque importate.
#
# fork (Linux) copia il processo cosi' com'e' e non ha questo problema — ed e'
# il motivo per cui lo stesso script puo' funzionare in CI e ciclare a vuoto
# sul mio PC.
#
# E' anche la ragione per cui il codice a livello di modulo e' un problema
# SERIO e non solo una questione di eleganza. In es_09 avevo lasciato degli
# esperimenti su lru_cache a livello globale: 4 secondi di time.sleep a ogni
# import, quindi a ogni run di pytest — e quel file non sarebbe stato
# utilizzabile in un programma che usa processi.
# Gli esperimenti si fanno in un playground, o sotto la guardia.
