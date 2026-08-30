class Persona:
    # Construttore, il self e' l'equivalente di this in js
    def __init__(self, nome, cognome):
        self.nome = nome
        self.cognome = cognome

    def saluta(self):
        print(f"ciao sono {self.nome}")

# Estendere una classe
class Insegnante(Persona):
    def __init__(self, nome, cognome, materia):
        super().__init__(nome, cognome)

        self.materia = materia

    def saluta(self):
        print(f"buogiorno sono {self.nome} {self.cognome} ed insegno {self.materia}")

    def dai_voto(self, voto):
        print(f"hai preso {voto}")

insegnante = Insegnante("Anna", "Neri", "Matematica")
insegnante.saluta()
insegnante.dai_voto(5)
