"""
18 - async for e async with: scriverli tu, non solo usarli

IN DUE RIGHE
`async for` e `async with` sono le versioni asincrone di `for` e `with`.
Li usi gia' senza saperlo (httpx, aiofiles, TaskGroup, Lock): qui vedi
come si costruiscono, cosi' smettono di essere magia.


==================  ASYNC GENERATOR  ==================

Una funzione `async def` che contiene `yield` diventa un async generator:
produce valori uno alla volta e puo' awaitare tra un valore e l'altro.

    async def righe(url):
        async with httpx.AsyncClient() as client:
            async with client.stream("GET", url) as r:
                async for riga in r.aiter_lines():
                    yield riga

    async for riga in righe(url):
        print(riga)

PERCHE' E' IMPORTANTE: e' streaming. Elabori i dati mentre arrivano,
senza tenerli tutti in memoria. Un file da 10GB o una risposta HTTP
infinita si leggono con memoria costante.

NB: dentro un async generator non puoi usare `return valore`, solo
`return` nudo. Serve a produrre una sequenza, non un singolo risultato.


==============  ASYNC ITERATOR (la forma esplicita)  ==============

L'async generator e' zucchero per una classe con due metodi:

    __aiter__(self)         -> restituisce l'iteratore (di solito self)
    async def __anext__()   -> restituisce il prossimo valore,
                               oppure solleva StopAsyncIteration per finire

Scriverlo a mano ha senso solo se l'iteratore deve avere anche uno
stato o altri metodi propri (es. un cursore di database con .close()).
Nel 90% dei casi l'async generator basta.


==============  ASYNC CONTEXT MANAGER  ==============

    async def __aenter__(self)                    -> cosa restituisce `as`
    async def __aexit__(self, exc_type, exc, tb)  -> pulizia garantita

E' il gemello di `__enter__`/`__exit__` (vedi 33_context_managers.py),
ma i due metodi possono awaitare: puoi aprire una connessione, fare un
handshake, chiudere il socket in modo pulito.

`__aexit__` viene chiamato SEMPRE, anche se dentro al blocco esplode
un'eccezione o arriva una cancellazione. Se restituisce True l'eccezione
viene soffocata: quasi sempre vuoi restituire None (cioe' niente).

La scorciatoia, quando non ti serve una classe:

    @contextlib.asynccontextmanager
    async def connessione():
        conn = await apri()
        try:
            yield conn        # tutto cio' che sta prima = __aenter__
        finally:
            await conn.close()  # tutto cio' che sta dopo = __aexit__

E' la forma che userai il 90% delle volte.
"""

import asyncio
from contextlib import asynccontextmanager


# ============  DEMO 1: async generator  ============


async def leggi_a_blocchi(totale: int, dimensione_blocco: int):
    """
    Simula una risposta HTTP in streaming: restituisce i dati un pezzo
    alla volta, senza mai tenerli tutti in memoria.
    """
    inviati = 0
    while inviati < totale:
        await asyncio.sleep(0.1)  # il tempo che i dati arrivino dalla rete
        blocco = min(dimensione_blocco, totale - inviati)
        inviati += blocco
        yield f"blocco di {blocco} byte ({inviati}/{totale})"


async def demo_async_generator():
    print("=== demo 1: async generator ===")

    async for blocco in leggi_a_blocchi(1000, 300):
        print(f"  ricevuto {blocco}")

    # Come per i generatori normali esistono le comprehension asincrone.
    lunghezze = [len(b) async for b in leggi_a_blocchi(600, 300)]
    print(f"  comprehension asincrona: {lunghezze}")


# ============  DEMO 2: async iterator scritto a mano  ============


class CursoreDatabase:
    """
    La forma esplicita: una classe che sa fare `async for` su se stessa.
    Qui ha senso perche' l'oggetto ha anche uno stato (la pagina corrente)
    e potrebbe esporre altri metodi.
    """

    def __init__(self, righe: list[str], per_pagina: int):
        self.righe = righe
        self.per_pagina = per_pagina
        self.posizione = 0

    def __aiter__(self):
        return self

    async def __anext__(self) -> list[str]:
        if self.posizione >= len(self.righe):
            raise StopAsyncIteration  # e' cosi' che si dice "ho finito"

        await asyncio.sleep(0.1)  # la query per la pagina successiva
        pagina = self.righe[self.posizione : self.posizione + self.per_pagina]
        self.posizione += self.per_pagina
        return pagina


async def demo_async_iterator():
    print("\n=== demo 2: async iterator a mano ===")

    cursore = CursoreDatabase([f"utente-{i}" for i in range(1, 8)], per_pagina=3)
    async for pagina in cursore:
        print(f"  pagina: {pagina}")


# ============  DEMO 3: async context manager  ============


class ConnessioneFinta:
    """La forma esplicita: due metodi, entrambi awaitabili."""

    def __init__(self, host: str):
        self.host = host

    async def __aenter__(self):
        print(f"  apro la connessione a {self.host}")
        await asyncio.sleep(0.2)  # handshake
        return self  # e' cio' che finisce dopo `as`

    async def __aexit__(self, exc_type, exc, tb):
        # Chiamato sempre: successo, errore o cancellazione.
        print(f"  chiudo la connessione a {self.host} (errore: {exc_type})")
        await asyncio.sleep(0.1)
        # Non restituendo True, un'eventuale eccezione continua a propagarsi.

    async def query(self, sql: str) -> str:
        await asyncio.sleep(0.1)
        return f"risultato di '{sql}'"


@asynccontextmanager
async def connessione_finta(host: str):
    """
    Stessa identica cosa della classe qui sopra, in 6 righe.
    Il codice prima dello yield e' __aenter__, quello nel finally e' __aexit__.
    """
    conn = ConnessioneFinta(host)
    await conn.__aenter__()
    try:
        yield conn
    finally:
        await conn.__aexit__(None, None, None)


async def demo_async_context_manager():
    print("\n=== demo 3: async context manager ===")

    async with ConnessioneFinta("db.example.com") as conn:
        print(f"  {await conn.query('SELECT 1')}")

    # La pulizia avviene anche quando dentro al blocco esplode qualcosa.
    try:
        async with ConnessioneFinta("db.example.com"):
            raise RuntimeError("errore a meta' transazione")
    except RuntimeError as e:
        print(f"  eccezione propagata regolarmente: {e}")

    print("  --- versione con @asynccontextmanager ---")
    async with connessione_finta("cache.example.com") as conn:
        print(f"  {await conn.query('GET chiave')}")


async def main():
    await demo_async_generator()
    await demo_async_iterator()
    await demo_async_context_manager()


asyncio.run(main())
