x = 5
y = 9

print(x - y)
print(x * y)
print(x / y)
print(x % y)
print(x ** 2)
print(x // 2) # Risultato arrotondato per difetto

x = 15
x += 2
x -= 2
x *= 2
x /= 2
x //= 2
x %= 2
x **= 2


x = min(6, 10, 25)
x = max(30, 40, 0)
x = abs(-5) # Valore assoluto
x = pow(5, 2) # Potenza

print(x)

numbers = range(0, 10)

# Equivalente di every in js ma senza callback
b = all(numbers)
print(b)

# Equivalente di some in js ma senza callback
b = any(numbers)
print(b)

scores = [
    { "name": "bob", "score": 20 },
    { "name": "Sandra", "score": 95 }
]

# {'name': 'Sandra', 'score': 95}
max_score = max(scores, key=lambda student: student["score"])

# {'name': 'bob', 'score': 20}
min_score = min(scores, key=lambda student: student["score"])

print(min_score)
print(max_score)
