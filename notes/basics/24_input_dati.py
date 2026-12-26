persona = {
    "nome": "Luca",
    "congnome": "Rossi",
    "eta": 35,
    "residenze": [{ "citta": "milano", "coordinate": (55, 45) }]
}

operazioni = ("aggiungere", "modificare", "eliminare")


def valida_input(input: str) -> tuple[str, str]:
    if "," not in input:
        raise Exception("La virgola e' necessaria")

    chiave, valore = input.split(",")
    if (not chiave or not valore):
        raise Exception("Chiave o valore non presente")

    return (chiave.strip(), valore.strip())

def upsert_persona(input: str, is_editing = False):
    chiave, valore = valida_input(input)

    if is_editing and not(chiave in persona):
        raise Exception(f"{chiave} chiave non presente")

    if not is_editing and chiave in persona:
        raise Exception(f"{chiave} chiave gia presente")

    persona[chiave] = valore

def elimina_key(chiave: str):
    if not(chiave in persona):
        raise Exception(f"{chiave} non e' una chiave valida")

    persona.pop(chiave)




def main():
    operazione = input("Cosa vuoi fare?: ")
    if (operazione not in operazioni):
        raise Exception(f"{operazione} non e' un'operazione valida")

    if operazione == operazioni[0]:
        input_aggiungi = input("Aggiungi chiave:valore separati da una virgola: ")
        upsert_persona(input_aggiungi)

    if operazione == operazioni[1]:
        input_modifica = input("Modifica chiave:valore separati da una virgola: ")
        upsert_persona(input_modifica, True)

    if operazione == operazioni[2]:
        input_elimina = input("Inserisci chiave da eliminare: ")
        elimina_key(input_elimina)

    print(persona)

while True:
    try:
        main()
    except Exception as e:
        print(e)
