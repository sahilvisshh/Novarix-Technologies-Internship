numbers = []
even_list = []
odd_list = []

n = int(input("How many values do you want to enter? "))

for i in range(n):
    value = int(input("Enter an integer: "))
    numbers.append(value)

for num in numbers:
    if num % 2 == 0:
        even_list.append(num)
    else:
        odd_list.append(num)

print("Original list:", numbers)
print("Even numbers:", even_list)
print("Odd numbers:", odd_list)