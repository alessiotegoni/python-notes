# asyncio — indice degli argomenti

Ogni file e' eseguibile da solo (`python 03_create_task_concorrenza.py`) e ha
in cima un commento che spiega l'argomento. L'ordine dei numeri e' l'ordine di
lettura consigliato.

## Fondamenta

| File | Argomento | Cerca qui se ti chiedi |
|---|---|---|
| [00_event_loop.py](00_event_loop.py) | **cos'e' l'event loop**, processo vs thread vs coroutine, un loop scritto a mano | l'event loop e' un thread? di che processo? |
| [01_sync_bloccante.py](01_sync_bloccante.py) | codice sincrono, metro di paragone | quanto ci mette senza asyncio |
| [02_coroutine_lazy.py](02_coroutine_lazy.py) | coroutine, `asyncio.run`, lazy vs Promise js | perche' `async` da solo non velocizza niente |
| [03_create_task_concorrenza.py](03_create_task_concorrenza.py) | `create_task`, quando parte davvero una task | come si ottiene la concorrenza |
| [04_ordine_await.py](04_ordine_await.py) | ordine degli `await` | se conta quale task awaito per prima |
| [05_blocking_code_nel_loop.py](05_blocking_code_nel_loop.py) | codice bloccante nel loop | perche' il mio codice async e' lento come prima |

## Eseguire piu' cose insieme

| File | Argomento | Cerca qui se ti chiedi |
|---|---|---|
| [07_gather_vs_taskgroup.py](07_gather_vs_taskgroup.py) | `create_task` / `gather` / `TaskGroup` | quale dei quattro modi usare |
| [08_gather_errori.py](08_gather_errori.py) | `gather(return_exceptions=...)` | `Promise.all` vs `Promise.allSettled` |
| [09_taskgroup_exceptiongroup.py](09_taskgroup_exceptiongroup.py) | `TaskGroup`, `ExceptionGroup`, `except*`, `.result()` / `.exception()` / `.cancelled()` | cosa succede alle altre task quando una fallisce |
| [17_as_completed_e_wait.py](17_as_completed_e_wait.py) | `as_completed`, `wait(FIRST_COMPLETED)` | i risultati man mano che arrivano, "vince il primo" |

## Primitive di sincronizzazione

| File | Argomento | Cerca qui se ti chiedi |
|---|---|---|
| [10_future.py](10_future.py) | `Future`, `get_running_loop`, `create_future`, `set_result`, `call_soon_threadsafe` | come si trasforma una callback in `await` |
| [11_lock.py](11_lock.py) | `Lock`, race condition, sezione critica | perche' serve un lock se c'e' un solo thread |
| [12_semaphore.py](12_semaphore.py) | `Semaphore`, `BoundedSemaphore`, limite di concorrenza | come limito le richieste HTTP simultanee |
| [13_event.py](13_event.py) | `Event`, `set` / `clear` / `wait` / `is_set` | come faccio partire N worker tutti insieme |
| [16_queue.py](16_queue.py) | `Queue`, produttore/consumatore, backpressure, `PriorityQueue` | come gestisco un flusso continuo di lavoro |

## Controllo del ciclo di vita

| File | Argomento | Cerca qui se ti chiedi |
|---|---|---|
| [15_timeout_e_cancellazione.py](15_timeout_e_cancellazione.py) | `asyncio.timeout`, `wait_for`, `cancel`, `shield`, shutdown pulito | come metto un limite di tempo, come si annulla una task |
| [18_async_iterator_e_context_manager.py](18_async_iterator_e_context_manager.py) | async generator, `async for`, `__aenter__`/`__aexit__`, `@asynccontextmanager` | come si scrive una libreria async |
| [19_introspezione_e_debug.py](19_introspezione_e_debug.py) | `all_tasks`, `current_task`, `print_stack`, `debug=True` | il programma e' appeso e non so perche' |
| [20_visualizza_con_viztracer.py](20_visualizza_con_viztracer.py) | timeline visuale di coroutine, thread e processi | voglio *vedere* cosa succede, non leggere print |

## Fuori dall'event loop: thread e processi

| File | Argomento | Cerca qui se ti chiedi |
|---|---|---|
| [06_thread_e_processi.py](06_thread_e_processi.py) | `to_thread`, `run_in_executor`, `ProcessPoolExecutor`, I/O-bound vs CPU-bound | cos'e' un thread, cos'e' un processo, quale uso |
| [14_gil_thread_vs_processi.py](14_gil_thread_vs_processi.py) | **il GIL**: come funziona, benchmark, race condition tra thread | perche' i thread non velocizzano il calcolo |
| [21_executor_vs_run_in_executor.py](21_executor_vs_run_in_executor.py) | `submit` + `as_completed` (sincrono) vs `run_in_executor`, `wrap_future`, `to_thread` vs pool dedicato | quale delle due forme di ProcessPool uso, e perche' |

## Esempio reale: scaricare e processare immagini

Stessa applicazione, quattro implementazioni in ordine crescente di qualita'.
Servono `requests`, `httpx`, `aiofiles`, `Pillow`.

| File | Cosa dimostra |
|---|---|
| [real_world_example_sync_v1.py](real_world_example_sync_v1.py) | tutto sincrono: il punto di partenza da battere |
| [real_world_example_async_v1.py](real_world_example_async_v1.py) | `to_thread` su libreria sincrona: download veloce, processing ancora lento (GIL) |
| [real_world_example_async_v2.py](real_world_example_async_v2.py) | download async nativo (`httpx` + `aiofiles`) e processing nei processi |
| [real_world_example_async_v3.py](real_world_example_async_v3.py) | versione finale: aggiunge `Semaphore` sui download e `CPU_WORKERS` sul pool |

## Regola di scelta, in tre righe

- Il lavoro **aspetta** rete/disco e c'e' una libreria async → `async`/`await`
- Il lavoro **aspetta** ma la libreria e' sincrona → `asyncio.to_thread`
- Il lavoro **calcola** e basta → `ProcessPoolExecutor` (uno per core)

## Vedere cosa succede sotto le quinte

Dentro il codice: [19_introspezione_e_debug.py](19_introspezione_e_debug.py).
Timeline visuale gia' pronta: [20_visualizza_con_viztracer.py](20_visualizza_con_viztracer.py) —
`viztracer` e' gia' installato nel `.venv` del progetto.

```
viztracer --log_async --open notes/basics/35_asyncio/20_visualizza_con_viztracer.py
```

Altri strumenti esterni:

| Strumento | Cosa mostra | Comando |
|---|---|---|
| **viztracer** | timeline nel browser di coroutine, thread e processi | `viztracer --log_async --open script.py` |
| **py-spy** | stack di tutti i thread di un processo gia' in esecuzione | `py-spy dump --pid 1234`, `py-spy top --pid 1234` |
| **debug mode** | avvisi automatici su codice bloccante e coroutine mai awaitate | `PYTHONASYNCIODEBUG=1 python script.py` |
| **Process Explorer** (Sysinternals) | albero dei processi e thread di ognuno, su Windows | interfaccia grafica |
| **aiomonitor** | console attaccata al loop vivo: elenco task e loro stack | `pip install aiomonitor` |

## Argomenti volutamente non coperti

Esistono ma non servono a un full-stack developer: `asyncio.Condition`,
`asyncio.Barrier`, gli Stream di basso livello (`open_connection`), i
Transport/Protocol, `loop.add_reader`. Se un giorno ti servissero, li usa per
te la libreria che stai adoperando (FastAPI, httpx, asyncpg).

## Cosa ho imparato sbagliando (dagli esercizi es_12 → es_19)

Sezioni appese ai file esistenti dopo la review degli esercizi, marcate
`--- da es_XX ---`. Sono gli errori veri, non la teoria: la teoria dice la
regola, l'esercizio dice come ci si sbaglia.

| File | Cosa ci ho aggiunto | Cerca qui se ti chiedi |
|---|---|---|
| [07_gather_vs_taskgroup.py](07_gather_vs_taskgroup.py) | `TaskGroup` = tutto o niente, `gather` = isolamento: sceglierli per semantica. Chiamare una coroutine non la esegue | ho neutralizzato lo strumento che ho scelto? perche' la mia comprehension e' sequenziale? |
| [08_gather_errori.py](08_gather_errori.py) | `return_exceptions=True` giusto (raccogliere esiti, dopo un `cancel`) e sbagliato (mascherare guasti) | quando quel parametro serve davvero |
| [10_future.py](10_future.py) | chi ASPETTA crea il future; `defaultdict(Future)` conserva le risposte orfane; `del nome` non cancella l'oggetto | perche' il mio bus di risposte perde memoria |
| [12_semaphore.py](12_semaphore.py) | dove si misura il picco (dentro il semaforo), decremento nel `finally`, due limitatori per due risorse | conto le coroutine attive o quelle in attesa? |
| [13_event.py](13_event.py) | poller interrompibile con `wait_for(stop.wait(), interval)`; N attese su un evento | perche' lo shutdown ci mette 30 secondi |
| [14_gil_thread_vs_processi.py](14_gil_thread_vs_processi.py) | `if __name__ == "__main__"` **obbligatorio** con `spawn` | perche' il mio script crea figli all'infinito |
| [15_timeout_e_cancellazione.py](15_timeout_e_cancellazione.py) | ordine dei context manager (semaforo fuori, timeout dentro), pulizia nel `finally`, shield lascia la task senza nessuno che la aspetti | dove metto il `cancel()`, perche' i miei task scadono senza aver provato |
| [16_queue.py](16_queue.py) | sentinella `object()` + `is`, il worker deve sopravvivere ai job, `PriorityQueue` e la parita' di priorita' | perche' `queue.join()` non ritorna mai |
| [17_as_completed_e_wait.py](17_as_completed_e_wait.py) | `FIRST_COMPLETED` include chi finisce sollevando; `gather(*as_completed(...))` si annullano | perche' il provider rotto vince la gara |
| [21_executor_vs_run_in_executor.py](21_executor_vs_run_in_executor.py) | il `gather` va **dentro** il `with` dell'executor; il pool va riusato; limite di `to_thread` | perche' il loop resta bloccato anche se ho spostato il calcolo |

Fuori da questa cartella, sempre dagli esercizi: `22_try_except.py` (PEP 758,
`raise` nudo, quando un `except` largo e' giusto), `12_dict.py` (sentinelle,
`defaultdict`, ordine delle chiavi), `14_classi_ed_oggetti.py` (`__eq__` azzera
`__hash__`, il setter di una property), `26_enums.py` (`Literal` non valida a
runtime, `get_args`, `frozen=True`), `4_booleani.py` (truthiness vs
`is not None`), `9_list.py` (`groupby` vuole `sorted`), `32_decorators.py`
(`*args, **kwargs` e' l'unica firma valida per un wrapper).
