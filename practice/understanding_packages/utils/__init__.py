# Nelle versioni di python vecchie
# questo file serviva per dichiarare
# che la folder padre fosse un package.

# Viene comunque spesso utilizzato perche
# inizializza il package runnando il codice
# all'interno di questo file quando
# qualcosa viene importato dai moduli del pacchetto
# (solo una volta, non per import)

# __name__ = utils
print(f"imported {__name__}")

# Non serve solo per runnare codice all'import
# del pacchetto ma puo anche essere un semplice modulo
# e quindi come tale riesportare quello che c'e nei
# moduli nel package in modo da avere degli import centralizzati

# from utils import format, sum, COLOR
# invece di
# from utils.math_util import sum
# from utils.string_util import format

# Il . (./ in js) dopo il from e' obbligatorio
# perche quando si runna un file (es. main)
# dentro __init__ gli import partono dalla posizione
# del file runnato e quindi e' necessario essere piu specifici.

# In base a dove runni il codice, gli imports
# funzioneranno in modo differente

# In caso runnassi il codice da __init__
# (non programmato per essere runnato)
# lancerebbe errore perche non riconoscerebbe
# di essere dentro un package e quindi non riuscirebbe
# a riconoscere gli import

from .math_util import sum
from .string_util import format

COLOR = "r"
