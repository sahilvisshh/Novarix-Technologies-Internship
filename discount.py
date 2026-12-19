amount = float(input("Enter the amount: "))

if amount < 1000:
    discount = 5
elif amount < 2000:
    discount = 10
elif amount < 4500:
    discount = 15
else:
    discount = 20

discount_amount = amount * discount / 100
final_amount = amount - discount_amount

print("Discount:", discount, "%")
print("Discount amount:", discount_amount)
print("Final amount:", final_amount)