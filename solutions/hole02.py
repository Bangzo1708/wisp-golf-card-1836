# Fizz by the rules: classic FizzBuzz for 1..100.
for n in range(1, 101):
    word = ""
    if n % 3 == 0:
        word += "Fizz"
    if n % 5 == 0:
        word += "Buzz"
    print(word or n)
