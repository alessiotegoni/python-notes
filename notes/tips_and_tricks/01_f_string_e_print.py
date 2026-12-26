# Quick debugging
name = "Bob"
age = 30

# name='Bob'
print(f"{name=}")
# age=30
print(f"{age=}")

print(f"{1 + 1 = }")
print(f"{len(name)=}")


# Print args

settings = {"sep": ", ", "end": "!\n"}
names = ["Bob", "James", "Sandra"]
print(*names, sep=", ", end=".\n")
print(*names, **settings)


# Strings are itarable

first, *_, last = "James"

print(*"james")

for letter in "James":
    print(letter)


# IIFE (funzione chiamata immediatamente)


@lambda _: _()
def setup():
    print("All setup")
    return 10


print(setup)


# Infinite reference

a = [1, 2]
# [1, 2, [...]]
a.append(a)
print(a)


# Reusable slices

numbers = list(range(1, 10))

# I numeri utilizzati come slice prima dei : hanno
# la stessa utilita della funzione slice()
# quindi il primo sara start, il secondo end
# ed il terzo step.

# [1, 3, 5, 7]
print(numbers[:8:2])

first_three = slice(0, 3)
rev = slice(None, None, -1)

# print(numbers[0:3])
print(numbers[first_three])

# print(numbers[::-1])
print(numbers[rev])


# Max and min with key

scores = [{"name": "bob", "score": 20}, {"name": "Sandra", "score": 95}]

# {'name': 'Sandra', 'score': 95}
max_score = max(scores, key=lambda student: student["score"])

# {'name': 'bob', 'score': 20}
min_score = min(scores, key=lambda student: student["score"])

print(min_score, max_score)

# Sum with booleans

# Il comportamento di sum() con i booleani:
# In Python, la classe bool è una sottoclasse di int.
# Questo significa che i valori booleani hanno un valore numerico
# ben preciso quando vengono usati in operazioni matematiche:

# • True equivale a 1
# • False equivale a 0

# Di conseguenza, sum() somma tutti questi 1 e 0.
# Poiché sommare 1 per ogni True equivale a contarli,
# il risultato finale sarà il numero totale di operazioni riuscite con successo .

results = [
    42,
    ValueError("Errore di input"),
    "Successo!",
    ZeroDivisionError("Divisione per zero"),
]

# Questo frammento di codice viene spesso usato
# quando si gestiscono task asincroni
# (ad esempio con asyncio.gather(..., return_exceptions=True))
conteggio = sum(not isinstance(result, BaseException) for result in results)

print(conteggio)  # Output: 2


# Walrus operator

# Usare una variabile ed assegnarla allo stesso tempo
print(n := 10)
print(n)

while user_input := input("<<<"):
    print(f"input: {user_input}")
