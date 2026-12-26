# Python — appunti di teoria

I miei appunti di Python, scritti mentre imparavo il linguaggio seguendo tutorial
e mettendo le mani sul codice. Non sono un corso e non pretendono di esserlo: sono
il quaderno che mi sono costruito per ritrovare le cose quando le dimentico.

Vengo da **Node.js / JavaScript**, quindi molte spiegazioni passano per il confronto
con quel mondo (`npm` ↔ `pip`, `node_modules` ↔ `.venv`, arrow function ↔ `lambda`).
Se arrivi anche tu da JS, dovrebbero risultarti familiari.

## Come si legge

Ogni file è **eseguibile da solo** e commentato riga per riga: la spiegazione sta nei
commenti, il codice sotto la dimostra.

```bash
python notes/basics/09_list.py
```

I numeri in `notes/basics/` sono l'ordine di lettura consigliato, dal più semplice al più
avanzato. Non serve seguirlo per forza — se cerchi un argomento preciso, vai diretto
al file.

## Indice

### `notes/` — la teoria

| # | File | Argomento |
|---|---|---|
| 01–02 | [tipi di dato](notes/basics/01_tipi_di_dato.py), [casting](notes/basics/02_casting.py) | tipi primitivi, conversioni |
| 03–05 | [stringhe](notes/basics/03_stringhe.py), [booleani](notes/basics/04_booleani.py), [matematica](notes/basics/05_matematica.py) | valori e operatori di base |
| 06–08 | [if](notes/basics/06_if_statements.py), [while](notes/basics/07_while_loop.py), [for](notes/basics/08_for_loop.py) | controllo di flusso |
| 09–12 | [list](notes/basics/09_list.py), [tuple](notes/basics/10_tuple.py), [set](notes/basics/11_set.py), [dict](notes/basics/12_dict.py) | le quattro collezioni e le loro differenze |
| 13 | [funzioni](notes/basics/13_funzioni.py) | parametri, default, type hints |
| 14–15 | [classi e oggetti](notes/basics/14_classi_ed_oggetti.py), [ereditarietà](notes/basics/15_ereditarieta.py) | OOP |
| 16–17 | [scope](notes/basics/16_scope_variabili.py), [moduli](notes/basics/17_moduli.py) | `global` / `nonlocal`, import |
| 18–20 | [datetime](notes/basics/18_datetime.py), [math](notes/basics/19_math_module.py), [json](notes/basics/20_json.py) | moduli della standard library |
| 21–22 | [pip](notes/basics/21_pip.py), [uv](notes/basics/22_uv.py) | gestione pacchetti |
| 23 | [try / except](notes/basics/23_try_except.py) | gestione degli errori |
| 24–26 | [input](notes/basics/24_input_dati.py), [formattazione stringhe](notes/basics/25_formattazione_stringhe.py), [file](notes/basics/26_handle_file.py) | I/O |
| 27–29 | [enums](notes/basics/27_enums.py), [argomenti CLI](notes/basics/28_command_line_args.py), [lambda e HOF](notes/basics/29_lambda_hof.py) | |
| 30–32 | [venv](notes/basics/30_venv.py), [chiamate API](notes/basics/31_api_call.py), [costanti](notes/basics/32_constants.py) | |
| 33–34 | [decoratori](notes/basics/33_decorators.py), [context manager](notes/basics/34_context_managers.py) | argomenti avanzati |
| 35 | **[asyncio](notes/basics/35_asyncio/)** | programmazione asincrona — 22 file, [indice dedicato](notes/basics/35_asyncio/README.md) |

Fuori numerazione, perché sono trasversali:

- **[notes/databases/mysql/](notes/databases/mysql/)** — connessione e query con `mysql-connector-python`
  (select, insert, update, delete, join).
- **[notes/databases/sqlite/](notes/databases/sqlite/)**: le stesse operazioni con `sqlite3`, senza server.
- **[notes/advanced/](notes/advanced/)**: elementi del linguaggio, oggetti e type hinting,
  più in profondità.
- **[notes/tips_and_tricks/](notes/tips_and_tricks/)** — trucchi raccolti qua e là:
  f-string di debug, unpacking, argomenti di `print`.

### `practice/` — piccoli progetti

Esercizi un po' più lunghi di un singolo file, scritti per mettere in pratica la teoria.

- **[practice/oop_project/](practice/oop_project/)** — un conto bancario con classi,
  per usare davvero l'ereditarietà invece di leggerla.
- **[practice/understanding_packages/](practice/understanding_packages/)**: come si organizza
  il codice in package e moduli.

## Ambiente

Scritto su **Windows 11 / PowerShell** con **Python 3.14**. Su Windows, con Smart App
Control attivo, gli eseguibili dentro il venv (`pip.exe`, `black.exe`) vengono bloccati:
la via che funziona sempre è invocarli come modulo, `python -m pip` invece di `pip`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Le dipendenze in [requirements.txt](requirements.txt) servono solo ad alcuni file
(`notes/basics/31_api_call.py` per `requests`, `notes/databases/mysql/` per il connettore). La maggior
parte degli appunti gira con Python liscio, senza installare niente.

`notes/basics/31_api_call.py` legge una API key da un file `.env` che non è versionato: se
vuoi eseguirlo, creane uno tuo con `API_KEY=...`.

## Nota

Gli appunti sono in italiano e riflettono il mio percorso, errori di gioventù compresi.
Li correggo e li amplio man mano che imparo.
