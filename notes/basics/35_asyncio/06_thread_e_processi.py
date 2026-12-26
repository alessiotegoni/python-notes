"""
06 - to_thread, run_in_executor, ProcessPoolExecutor

La soluzione al problema del file 05: se la funzione bloccante non ha
una versione async, la si sposta FUORI dal thread dell'event loop.
Qui la stessa `fetch_data` sincrona (con time.sleep) viene eseguita
prima in due thread, poi in due processi. In entrambi i casi il totale
scende a ~2s invece di 3s.


=====================  PRIMA IL VOCABOLARIO  =====================

PROCESSO
    Un programma in esecuzione, con la SUA memoria privata. Quando lanci
    `python script.py` il sistema operativo crea un processo. Due processi
    non vedono le variabili l'uno dell'altro: sono due case separate.

THREAD
    Un "filo di esecuzione" dentro un processo. Un processo puo' averne
    tanti, e tutti condividono la STESSA memoria: le stesse variabili,
    gli stessi oggetti. Sono stanze della stessa casa. Creare un thread
    costa poco (microsecondi), creare un processo costa molto (decine di
    millisecondi: va copiato/riavviato l'interprete python).

CORE (nucleo della CPU)
    L'unita' fisica che esegue istruzioni. Un core esegue una istruzione
    alla volta. Con 8 core il sistema puo' far girare davvero 8 thread
    nello stesso identico istante (parallelismo vero). Con 1 core il
    sistema alterna velocemente i thread e sembra che siano simultanei
    (concorrenza, non parallelismo).

    concorrenza = piu' lavori in corso, alternati
    parallelismo = piu' lavori eseguiti nello stesso istante fisico

I/O-BOUND vs CPU-BOUND
    I/O-bound: il tempo se ne va ASPETTANDO qualcosa di esterno (rete,
    disco, database). La CPU e' ferma a girarsi i pollici.
    CPU-bound: il tempo se ne va CALCOLANDO (ridimensionare immagini,
    comprimere, hashare, cicli su milioni di elementi). La CPU e' al 100%.

    E' la distinzione piu' importante di tutto il file: decide lo
    strumento da usare.


==============  IL GIL, E PERCHE' ESISTONO I PROCESSI  ==============

Nel CPython standard esiste il GIL (Global Interpreter Lock): un lucchetto
unico per processo che permette a UN SOLO thread alla volta di eseguire
bytecode python. Quindi 8 thread python non usano 8 core: si passano il
lucchetto a turno su un core solo.

Ma il GIL viene RILASCIATO quando un thread si mette in attesa di I/O o
entra in codice C che non tocca oggetti python (time.sleep, socket,
lettura file, molte funzioni di numpy/Pillow). Ecco la conseguenza
pratica, ed e' tutto quello che devi ricordare:

    Lavoro I/O-bound  -> i thread funzionano benissimo (aspettano insieme)
    Lavoro CPU-bound  -> i thread NON danno nessun guadagno (GIL) e serve
                         un processo per ogni core

(Nota: python 3.13+ offre anche una build sperimentale "free-threaded"
senza GIL, che va installata a parte. La build normale, quella che stai
usando, il GIL ce l'ha.)


====================  I TRE STRUMENTI  ====================

asyncio.to_thread(func, *args)
    Zucchero sintattico: prende una funzione SINCRONA, la esegue in un
    thread separato preso da un pool interno, e ti restituisce un
    awaitable. Il loop resta libero mentre quel thread lavora.
    E' la scelta di default per rendere non bloccante una libreria
    sincrona che fa I/O.

loop.run_in_executor(executor, func, *args)
    La versione esplicita e piu' vecchia: gli dici TU in quale pool
    eseguire. `executor=None` usa il ThreadPoolExecutor di default
    (ed e' esattamente cio' che to_thread fa dietro le quinte).
    Serve quando vuoi controllare il pool: numero di worker, oppure un
    ProcessPoolExecutor invece dei thread.
    NB: accetta solo argomenti posizionali. Per i keyword argument si usa
    functools.partial(func, x=1).

ProcessPoolExecutor(max_workers=N)
    Un pool di N processi python separati. Ogni processo ha il suo
    interprete e il suo GIL, quindi N core lavorano davvero in parallelo.
    E' l'unico modo di accelerare il lavoro CPU-bound.
    Il prezzo: argomenti e risultati devono viaggiare tra processi, quindi
    vengono serializzati con pickle (copiati, non condivisi). Conviene
    solo se il calcolo dura molto piu' del trasferimento dei dati.

    max_workers=os.cpu_count() e' il valore tipico: un processo per core.
    E' esattamente cio' che nel real_world_example si chiama CPU_WORKERS.


====================  COME SCEGLIERE  ====================

    Il lavoro aspetta rete/disco e ha una libreria async?  -> async/await
    Aspetta rete/disco ma la libreria e' sincrona?         -> to_thread
    Calcola e basta (CPU al 100%)?                         -> ProcessPool

Vedi anche il file 14 per la dimostrazione misurata di perche' i thread
non accelerano il lavoro CPU-bound.

Gli stessi executor si usano anche SENZA asyncio, con `executor.submit()`
e `as_completed()`: e' l'API sincrona di concurrent.futures, e dentro una
coroutine blocca il loop. Differenze, casi d'uso e scelta tra to_thread e
un pool dedicato: file 21.


IL GUARDIA `if __name__ == "__main__"` E' OBBLIGATORIO QUI
Su Windows e macOS i processi figli non ereditano la memoria del padre:
vengono avviati da zero e RE-IMPORTANO questo file per ritrovare
`fetch_data`. Senza il guardia, l'import rieseguirebbe anche `main()`,
che creerebbe altri processi, all'infinito. Con il guardia, nel figlio
`__name__` vale "__mp_main__" e il blocco non parte.

Nota su print e processi: `flush=True` serve perche' l'output dei
processi figli passa da un buffer che potrebbe svuotarsi tardi, facendo
apparire le righe fuori ordine.

Output atteso: ~2s per la parte thread + ~2s per la parte process.
"""

import asyncio
import time
from concurrent.futures import ProcessPoolExecutor


def fetch_data(param):
    print(f"Do something with {param}...", flush=True)
    time.sleep(param)
    print(f"Done with {param}", flush=True)
    return f"Result of {param}"


async def main():
    # ---- Run in Threads --------------------------------------------
    # to_thread restituisce un awaitable: qui viene anche avvolto in una
    # task, cosi' i due thread partono entrambi prima del primo await.
    task1 = asyncio.create_task(asyncio.to_thread(fetch_data, 1))
    task2 = asyncio.create_task(asyncio.to_thread(fetch_data, 2))
    result1 = await task1
    print("Thread 1 fully completed")
    result2 = await task2
    print("Thread 2 fully completed")

    # ---- Run in Process Pool ---------------------------------------
    # get_running_loop() restituisce l'event loop attualmente in
    # esecuzione. Serve perche' run_in_executor e' un metodo del loop,
    # non una funzione del modulo asyncio.
    loop = asyncio.get_running_loop()

    # Il `with` garantisce che i processi vengano chiusi e attesi in uscita.
    with ProcessPoolExecutor() as executor:
        # run_in_executor restituisce gia' un future schedulato: il lavoro
        # parte subito, non serve create_task.
        task1 = loop.run_in_executor(executor, fetch_data, 1)
        task2 = loop.run_in_executor(executor, fetch_data, 2)

        result1 = await task1
        print("Process 1 fully completed")
        result2 = await task2
        print("Process 2 fully completed")

    return [result1, result2]


if __name__ == "__main__":
    t1 = time.perf_counter()

    results = asyncio.run(main())
    print(results)

    t2 = time.perf_counter()
    print(f"Finished in {t2 - t1:.2f} seconds")
