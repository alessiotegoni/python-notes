citta = ["milano", "roma", "napoli", "perugia", "bari", "fivizzano"]
i = 0

while i < len(citta):
    city = citta[i]
    i += 1
    if city == "fivizzano": continue
    if city == "milano": break # break blocca tutto ed esce dal ciclo,
                               # neanche il codice dentro else viene eseguito
    print(city)
else:
    print(f"while finito: {i} citta")
