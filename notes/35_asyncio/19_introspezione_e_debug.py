"""
19 - Vedere dietro le quinte: introspezione e debug mode

IN DUE RIGHE
asyncio non e' una scatola nera: puoi chiedergli in ogni momento quali
task esistono, dove sono ferme e chi sta bloccando il loop.
Sono gli strumenti da usare quando "il programma e' appeso e non so
perche'".


==================  CHI STA GIRANDO ADESSO  ==================

    asyncio.current_task()   -> la Task dentro cui stai eseguendo
    asyncio.all_tasks()      -> set di TUTTE le task non ancora finite

    task.get_name() / set_name()  -> il nome (default: "Task-1", "Task-2"...)
    task.get_coro()               -> la coroutine che ci sta dentro
    task.done() / cancelled()     -> stato
    task.print_stack()            -> stampa DOVE la task e' ferma adesso

DAI SEMPRE UN NOME ALLE TASK:

    asyncio.create_task(scarica(url), name=f"download {url}")

Costa zero e trasforma un log illeggibile ("Task-7 pendente") in uno
utile ("download https://... pendente"). E' la prima cosa che vorrai
quando qualcosa si blocca in produzione.


====================  IL DEBUG MODE  ====================

    asyncio.run(main(), debug=True)

oppure, senza toccare il codice:

    PYTHONASYNCIODEBUG=1 python script.py

Cosa attiva:
  1) avvisa quando una callback occupa il loop troppo a lungo
     ("Executing <Task...> took 0.512 seconds") -> e' il RILEVATORE
     AUTOMATICO del problema del file 05, il codice bloccante;
  2) avvisa se una coroutine non viene mai awaitata;
  3) avvisa se una task viene distrutta mentre e' ancora pendente;
  4) tiene traccia di dove ogni task e' stata creata, cosi' i traceback
     puntano al punto giusto.

La soglia del punto 1 e' regolabile:

    loop.slow_callback_duration = 0.1   # secondi, default 0.1

In sviluppo tienilo sempre acceso: costa un po' di performance e ti
risparmia ore.


=============  STRUMENTI ESTERNI (fuori da questo file)  =============

    viztracer     -> timeline visuale nel browser di task, thread e
                     processi:  pip install viztracer
                                viztracer script.py  &&  vizviewer result.json
    py-spy        -> guarda un processo GIA' in esecuzione senza toccarlo:
                     py-spy dump --pid 1234   (stack di tutti i thread)
                     py-spy top --pid 1234    (tipo `top`, per funzione)
    aiomonitor    -> console telnet attaccata al loop vivo: elenco task,
                     stack di ognuna, tutto a runtime
"""

import asyncio
import sys
import time


# ============  DEMO 1: chi sono e chi c'e' in giro  ============


async def lavoratore(nome: str, durata: float):
    task = asyncio.current_task()
    print(f"  [{nome}] sto girando dentro la task chiamata '{task.get_name()}'")
    await asyncio.sleep(durata)


async def demo_chi_ce():
    print("=== demo 1: all_tasks e nomi ===")

    asyncio.create_task(lavoratore("A", 1.0), name="lavoratore-A")
    asyncio.create_task(lavoratore("B", 2.0), name="lavoratore-B")
    await asyncio.sleep(0.1)  # lascia partire le due task

    print(f"\n  task attive: {len(asyncio.all_tasks())}")
    for task in asyncio.all_tasks():
        print(f"    - {task.get_name():<20} done={task.done()}")

    # Aspetta che finiscano, escludendo la task corrente (se stessa).
    rimaste = asyncio.all_tasks() - {asyncio.current_task()}
    await asyncio.gather(*rimaste)


# ============  DEMO 2: un monitor che fotografa il loop  ============


async def monitor(intervallo: float = 0.5):
    """
    Il "visualizzatore del poveraccio": una task che ogni tot stampa
    l'elenco di tutte le altre e dove sono ferme.
    Con print_stack() vedi la riga esatta in cui ognuna e' sospesa.
    """
    while True:
        await asyncio.sleep(intervallo)
        altre = asyncio.all_tasks() - {asyncio.current_task()}
        if not altre:
            return
        print(f"\n  --- {len(altre)} task vive ---")
        for task in sorted(altre, key=lambda t: t.get_name()):
            print(f"    {task.get_name()}")
            # print_stack scrive su stderr per default: senza file=stdout
            # l'output si mescolerebbe fuori ordine con le print.
            task.print_stack(limit=1, file=sys.stdout)


async def catena(passi: int):
    for _ in range(passi):
        await asyncio.sleep(0.4)


async def demo_monitor():
    print("\n=== demo 2: monitor delle task vive ===")

    task_monitor = asyncio.create_task(monitor(0.5), name="monitor")
    async with asyncio.TaskGroup() as tg:
        tg.create_task(catena(2), name="catena-veloce")
        tg.create_task(catena(4), name="catena-lenta")

    task_monitor.cancel()


# ============  DEMO 3: il debug mode smaschera il codice bloccante  ============


async def coroutine_educata():
    await asyncio.sleep(0.5)


async def coroutine_maleducata():
    """Blocca il loop mezzo secondo: con debug=True asyncio lo denuncia."""
    time.sleep(0.5)


async def main_debug():
    print("\n=== demo 3: debug mode ===")
    print("  (guarda il WARNING 'Executing ... took 0.5 seconds' qui sotto)\n")

    loop = asyncio.get_running_loop()
    loop.slow_callback_duration = 0.1  # denuncia tutto cio' che supera 100ms

    await coroutine_educata()    # nessun avviso: cede il controllo
    await coroutine_maleducata()  # avviso: tiene il loop occupato


async def main():
    await demo_chi_ce()
    await demo_monitor()


if __name__ == "__main__":
    asyncio.run(main())
    # Un secondo run, questa volta in debug mode.
    asyncio.run(main_debug(), debug=True)
