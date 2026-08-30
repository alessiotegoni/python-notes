# import my_module as mm
from my_module import persona, saluta
import my_module

# Nome del file modulo
print(my_module.__name__)

nome = persona["nome"]
saluta(nome)

import platform
import math

math.floor(2.90)

# Ritorna una list di tutti i metodi dell'elemento che gli viene passato
print(dir(persona))
