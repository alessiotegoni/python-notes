# PIP e' un package manager per python (come npm per node)
# Il registry online e' https://pypi.org/

# Per installare pacchetto a livello globale
# py -m pip install [package]

# Per installare una specifica versione
# py -m pip install [package]==[versione]

# Per aggiornare un pacchetto all'ultima versione
# py -m pip install -U [package]

# Per mostrare le info di un pacchetto
# py -m pip show [package]

# Per disinstallare un pacchetto
# py -m pip uninstall [package]

# Per salvare tutti i pacchetti installati (con le versioni esatte) in un file
# py -m pip freeze > requirements.txt

# requirements.txt e' l'equivalente del package.json di node: e' l'elenco delle
# dipendenze del progetto. Serve perche' i pacchetti NON si committano (come non si
# committa node_modules): invece condividi questo file, e chi scarica il progetto
# ricrea lo stesso ambiente installando da li'.

# Per reinstallare tutti i pacchetti elencati nel file (come "npm install")
# py -m pip install -r requirements.txt

import camelcase

c = camelcase.CamelCase()

print(c.hump("ciao sono morgan"))
