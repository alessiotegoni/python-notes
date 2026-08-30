def fai_la_pasta(tipo_pasta: str, con_sugo = True) -> None:
    print(tipo_pasta)
    if con_sugo:
        print("sugo")

# Positional arguments

# Consigliato utilizzarli quando
# ci sono 2, 3 args
fai_la_pasta("spaghetti", False)

# Arbitrary keyword arguments

# Consigliato utilizzarli quando
# ci sono piu di 3 args
fai_la_pasta(tipo_pasta="pizza")

# Mixed arguments

# Il positional arg deve stare
# prima del keyword arg
fai_la_pasta("pizza", con_sugo=False)

# Funziona come il rest operator in js,
# ma ritorna una tupla
# La type inference e' differente da typescript
# qui basta solamente definire il tipo del singolo
# elemento passato alla funzione e automaticamente
# lo mappa dentro tuple[int], in ts no
def total(*args: int):
    print(sum(args))

total(1, 2, 4, 5, 6)

# Keywords arguments

# Funziona come il rest operator in js,
# ma ritorna un dict
# si aspetta argomenti passati tramite keywords
def fai_la_pasta_2(**kwargs: str):
    print(kwargs)

fai_la_pasta_2(primo="Spaghetti", secondo="Pasta frola")

# Return

def clean_name(name: str):
    """
    Documentazione funzione
    Args:
        name (str): Name to clean
    Returns:
        cleand_names (tuple): Tupla
    """
    lo_cleaned = name.strip().lower()
    up_cleaned = name.strip().upper()
    # Il return sara una tupla con questi due valori dentro
    return lo_cleaned, up_cleaned

cln_name = clean_name(" TS ") # Tupla
lo_name, up_name = clean_name(" Morgan ") # Stringhe

help(clean_name)

# Le funzioni possono ricevere il packing di entrambi i tipi di args,
# positionals e key words args
def tea_order(customer_name: str, tea_type: str, *args, **kwargs):
    print(customer_name, "ordered a", tea_type, "tea")

    for arg in args:
        print("   - Add", arg)

    for key, value in kwargs.items():
        print("   - Add", key, ":", value)

tea_order("Alice", "chamomille")
tea_order("Tony", "black", "ota", sweetener="honey")
