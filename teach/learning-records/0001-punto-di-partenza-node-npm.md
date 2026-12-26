# 0001 — Punto di partenza: Node/npm come ponte, e i vincoli di Windows

**Data:** 2026-07-09

## Contesto
Prima sessione. Il learner segue un corso Python (file `1_*.py`…`29_*.py`), arrivato
a venv/pip. Viene da Node/npm: NON è un principiante di gestori di pacchetti o di
isolamento delle dipendenze — quei concetti li possiede già dal mondo JS.

## Cosa ho imparato sul learner (zona di sviluppo prossimale)
- Il modo più efficace di insegnargli è **per analogia con Node**, non da zero.
  La tabella `node_modules ↔ .venv`, `npm ↔ pip`, `package.json ↔ requirements.txt`
  ha fatto da spina dorsale della Lezione 01.
- I suoi ostacoli reali NON erano concettuali ma **ambientali (Windows)**:
  1. Il corso usa comandi **bash** (`source`) che non esistono in PowerShell.
  2. **Smart App Control** è attivo (`VerifiedAndReputablePolicyState = 1`) e blocca
     gli `.exe` generati dai venv (`pip.exe`).

## Decisioni / regole insegnate (potrebbero servire in futuro)
- Attivazione su PowerShell: `.\.venv\Scripts\Activate.ps1` (mai `source`).
- **Regola d'oro trasversale**: usare sempre `python -m <tool>` invece di `<tool>.exe`.
  Questa regola tornerà utile per OGNI futuro strumento CLI (black, flake8, pytest,
  uvicorn…): ricordarsene nelle prossime lezioni.
- Possibile ostacolo non ancora incontrato: `Set-ExecutionPolicy -Scope CurrentUser
  RemoteSigned` se PowerShell blocca l'esecuzione di `Activate.ps1`. Documentato nel
  cheat sheet ma non ancora verificato sul suo sistema.

## Chiarimento emerso in sessione (globale vs venv)
Il learner ha chiesto se `python -m pip` installi nel venv o globalmente. Concetto
chiarito e aggiunto ai documenti (cheat sheet + callout nella lezione):
- Non è il comando a decidere, ma **quale `python` è attivo**. `(.venv)` nel prompt →
  venv; altrimenti → globale.
- Globale di proposito: `deactivate` poi `py -m pip install …`.
- Regola sana ribadita: quasi tutto nel venv; globale ~ `npm install -g`, con parsimonia;
  per tool CLI globali → `pipx` (da introdurre più avanti).

Dato di sistema utile: il **python globale reale** è
`C:\Users\tegon\AppData\Local\Python\pythoncore-3.14-64\python.exe`.
Il launcher `py` segue `VIRTUAL_ENV`: se impostato, lancia il python del venv (per questo
in sessione `py` e il python del venv coincidevano).

## Prossimi passi possibili
- `requirements.txt`: freeze / install -r, e il parallelo con lockfile (già accennato).
- Concetto di "quale python è attivo" (`Get-Command python`) — utile perché lui ha
  sia `py` launcher sia il python del venv.
- Nota: `.venv/Scripts` contiene già `idna.exe` e `normalizer.exe` → segno che ha già
  installato `requests` (o simili) con `python -m pip`. Il fix è quindi già in uso.
