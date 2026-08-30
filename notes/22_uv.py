# UV e' un package manager per python scritto in Rust, molto piu' veloce di pip
# (10-100x). Non gestisce solo i pacchetti: gestisce anche i virtual environment,
# le versioni di Python e il progetto stesso. E' l'equivalente di pnpm/bun per node.
# Docs: https://docs.astral.sh/uv/

# --- INSTALLAZIONE DI UV ---

# Su Windows (PowerShell):
# powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Per aggiornare uv stesso
# uv self update

# --- DIFFERENZE PRINCIPALI CON PIP ---

# 1. VELOCITA': risolve e installa le dipendenze in parallelo, con una cache
#    globale condivisa tra progetti (non riscarica mai lo stesso pacchetto).
#
# 2. VENV AUTOMATICO: con pip devi creare e attivare il venv a mano
#    (py -m venv .venv, poi .venv\Scripts\activate). Con uv non serve:
#    "uv add" e "uv run" creano e usano il venv da soli.
#
# 3. PYPROJECT.TOML invece di requirements.txt: le dipendenze vivono in
#    pyproject.toml (l'equivalente vero del package.json) e uv lo aggiorna
#    da solo quando aggiungi/rimuovi pacchetti. Con pip invece devi ricordarti
#    di fare "pip freeze > requirements.txt" a mano dopo ogni installazione.
#
# 4. LOCKFILE: uv genera uv.lock con le versioni esatte di tutto l'albero
#    delle dipendenze (come package-lock.json). Chiunque cloni il progetto
#    ottiene ESATTAMENTE lo stesso ambiente. pip da solo non ce l'ha.
#
# 5. GESTIONE DI PYTHON: uv scarica e gestisce anche le versioni di Python,
#    cosa che pip non puo' fare (pip gira DENTRO un Python gia' installato).

# --- CREARE UN PROGETTO ---

# Crea un nuovo progetto (genera pyproject.toml, .python-version, .gitignore, main.py)
# uv init [nome-progetto]

# Oppure inizializza la cartella corrente
# uv init

# --- GESTIONE PACCHETTI (i comandi che usi ogni giorno) ---

# Installa un pacchetto e lo aggiunge a pyproject.toml (come "npm install [package]")
# AUTOMATISMO: se il venv non esiste lo crea, aggiorna uv.lock, tutto in un comando
# uv add [package]

# Installa una versione specifica
# uv add [package]==[versione]

# Installa come dipendenza di sviluppo (come "npm install -D")
# uv add --dev [package]

# Aggiorna un pacchetto all'ultima versione
# uv add [package] --upgrade

# Disinstalla un pacchetto e lo rimuove da pyproject.toml
# uv remove [package]

# Mostra l'albero delle dipendenze del progetto
# uv tree

# --- SINCRONIZZAZIONE (l'equivalente di "npm install" dopo un clone) ---

# Ricrea l'ambiente esatto dal lockfile: crea il venv, installa la versione
# giusta di Python se manca, installa tutte le dipendenze
# uv sync

# Aggiorna il lockfile all'ultima versione compatibile di tutti i pacchetti
# uv lock --upgrade

# --- ESEGUIRE CODICE ---

# Esegue uno script DENTRO il venv del progetto, senza doverlo attivare a mano
# AUTOMATISMO: prima di eseguire fa un sync implicito, quindi l'ambiente
# e' sempre allineato a pyproject.toml — impossibile avere dipendenze mancanti
# uv run main.py

# Esegue un comando qualsiasi nel venv (es. pytest, un modulo, ecc.)
# uv run pytest
# uv run python -m http.server

# --- GESTIONE VERSIONI DI PYTHON ---

# Installa una versione di Python (non serve andare su python.org)
# uv python install 3.13

# Elenca le versioni disponibili/installate
# uv python list

# Blocca la versione di Python del progetto (scrive .python-version)
# uv python pin 3.13

# --- TOOL GLOBALI (l'equivalente di "npx") ---

# Esegue un tool senza installarlo nel progetto, in un ambiente isolato usa e getta
# uvx ruff check
# uvx black .

# Installa un tool a livello globale (come "npm install -g")
# uv tool install ruff

# --- COMPATIBILITA' CON PIP ---

# uv include un'interfaccia pip-compatibile: stessi comandi, ma velocissimi.
# Utile per progetti vecchi che usano ancora requirements.txt
# uv pip install [package]
# uv pip install -r requirements.txt
# uv pip freeze

# --- RIEPILOGO: PIP vs UV ---

# pip                                  | uv
# -------------------------------------|----------------------------------
# py -m venv .venv + activate          | (automatico)
# py -m pip install [package]          | uv add [package]
# py -m pip uninstall [package]        | uv remove [package]
# py -m pip freeze > requirements.txt  | (automatico: pyproject.toml + uv.lock)
# py -m pip install -r requirements.txt| uv sync
# py main.py (col venv attivo)         | uv run main.py
# (non puo' installare Python)         | uv python install 3.13
