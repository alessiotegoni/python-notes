# Un file per essere scritto correttamente alla fine delle operazioni
# va fatto il .close() perche fino ad allora python salva tutto in memoria
# e non applica le operazioni

# Senza il context manager il file non verrebbe quindi mai scritto
# invece esso fa il close in automatico e gestisce pure gli errori senza
# try/catch eseguendo comunque le operazioni prima del raise dell'errore

with open("books.txt", "w") as file:
    file.write("Platone")
    1 / 0
    file.write("Camillo benso")

# Al posto di innestare i context managers per utilizzarli di piu
# sara' necessario l'utilizzo della virgola ","
with open("books.txt", "w") as input_file, open("catalog.txt", "w") as output_file:
    titles = input_file.read().split("\n")
    titles.sort()
    output_file.write("\n".join(titles))

# I context managers sono utili soprattutto quando abbiamo bisogno
# che python gestisca per noi errori e chiusura in automatico
 # es. connessioni e query al db

import sqlite3

with sqlite3.connect("books.db") as connection:
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS BOOKS (
            id INTEGER AUTO_INCREMENET PRIMARY KEY,
            title TEXT
        )
    """)

# Dietro le quinte il context manager utilizza i due dunder methods
# __enter__ e __exit__, il primo viene runnato allo start
# e cio che ritorna sara la variabile dichiarata dopo as,
# il secondo viene runnato all'end, quindi anche dopo un errore

class ContextManager:
    def __enter__(self):
        print("Entering context")
        return "Some resources"

    def __exit__(self, exc_type, exc, tb):
        print("Exiting context")
        # Ritornando True dici a python di non lanciare
        # errori se ce ne sono
        return True

# Entering context
# Using Some resources
# Exiting context

with ContextManager() as cm:
    print(f"Using {cm}")


# --- da es_10, es_14, es_15, es_16 ---
# NEL `try` CI VA SOLO CIO' CHE IL `finally` DEVE COMPENSARE.
#
# La risorsa si acquisisce PRIMA del try. E' l'errore che ho ripetuto in
# quattro esercizi diversi, sempre nella stessa forma.

class Connection:
    def open(self): print("  aperta")
    def close(self): print("  chiusa")

connection = Connection()

# ❌ Se open() fallisse, il finally chiamerebbe close() su una connessione
#    mai aperta.
# try:
#     connection.open()
#     ...
# finally:
#     connection.close()

# ✅ Il setup sta fuori: il finally compensa solo cio' che e' stato fatto.
connection.open()
try:
    print("  lavoro")
finally:
    connection.close()

# Stessa cosa con una coda (es_16): `queue.task_done()` compensa `queue.get()`,
# quindi il get sta PRIMA del try. Mettendolo dentro, una cancellazione che
# arriva mentre il worker e' fermo sul get farebbe scattare comunque il
# finally, chiamando task_done per un elemento mai ricevuto — e task_done
# chiamato piu' volte del dovuto solleva ValueError.
#
# E con un contatore a mano (es_15): se incremento prima e decremento dopo un
# await che puo' sollevare, il decremento va nel finally. Nota che il permesso
# di un semaforo viene rilasciato correttamente SENZA che ci pensi io, perche'
# `async with` ha il suo finally dentro: e' il codice scritto a mano che quella
# protezione non ce l'ha.


# --- da es_10 ---
# QUANDO CLASSE E QUANDO @contextmanager
#
#   classe (__enter__/__exit__)  -> quando il context manager ha uno STATO che
#                                   il chiamante interroga (t.elapsed,
#                                   session.log(...)), cioe' quando __enter__
#                                   restituisce un oggetto con dei metodi;
#   @contextmanager              -> quando e' solo "fai questo prima, quello
#                                   dopo", senza niente da esporre.
#
# In FastAPI ritrovo la seconda forma due volte: nel `lifespan` (setup
# all'avvio, cleanup allo spegnimento, con uno yield in mezzo) e nelle
# dipendenze con yield, che sono questo pattern applicato al ciclo di vita di
# una richiesta — apri una sessione di database, la cedi all'endpoint, la
# chiudi comunque vada.
#
# E @contextmanager funziona PERCHE' i generatori si mettono in pausa: lo yield
# e' il punto in cui il controllo passa al blocco with, e la ripresa avviene
# all'uscita. Capito yield come "pausa che conserva lo stato", e' capito anche
# questo.


# --- da es_10 ---
# __exit__ che restituisce True SOPPRIME l'eccezione. Non ritornare niente
# (None, falsy) la lascia propagare — ed e' quasi sempre cio' che si vuole.
#
# Altro punto: se la pulizia dentro __exit__ puo' fallire, la sua eccezione
# SOSTITUISCE quella del blocco with. Chi stava diagnosticando un ValueError si
# ritrova un PermissionError e la causa vera sparita: l'eccezione che stava gia'
# viaggiando ha la precedenza su quella della pulizia.
#
# E il test canonico per "c'e' stata un'eccezione?" e' `exc_type is not None`,
# non la truthiness di exc_value.


# --- da es_10 ---
# Piu' context manager su una riga sola, invece di annidarli:
#
#   async with semaphore, asyncio.timeout(5):
#       ...
#
# L'ORDINE CONTA (es_19): semaforo FUORI, timeout DENTRO. Invertendoli, il
# tempo passato ad aspettare il proprio turno consumerebbe il budget del
# timeout, e con molti task in coda scadrebbero tutti senza aver mai provato
# a fare il lavoro.
