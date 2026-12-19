num = int(input("Enter an integer: "))

if num % 2 == 0 and num % 3 == 0:
    print("This number is divisible by 2 and 3")
elif num % 3 == 0:
    print("This number is only divisible by 3")
else:
    print("This number is not divisible by 3")