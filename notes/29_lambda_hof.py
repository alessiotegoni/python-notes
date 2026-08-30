 # lambda e' tipo l'arrow function in js
 # solamente che al posto delle () per wrappare
 # gli argomenti utilizzi la keyword lambda
squared = lambda num : num * num
# e' la stessa cosa di scrivere
def squared(num): return num * num

print(squared(2))

addTwo = lambda num: num + 2
print(addTwo(3))

sum = lambda a, b : a + b
print(sum(2, 2))

######## HOF (HIGHT ORDER FUNCTIONS) ###########

def fnBuilder(x):
    return lambda num : num + x

addTen = fnBuilder(10)
addTwenty = fnBuilder(20)

print(addTen(50))
print(addTwenty(50))

numbers = range(0, 20)

########################

squared_nums = map(lambda num : num * num, numbers)
print(list(squared_nums))

########################

odd_nums = filter(lambda num : not(num % 2), numbers)
print(list(odd_nums))

########################

from functools import reduce

total = reduce(lambda acc, curr: acc + curr, numbers, 10)
print(total)
