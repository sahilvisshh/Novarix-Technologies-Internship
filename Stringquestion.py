
items = [10, "Apple", 25, "Banana", 30, 45, "Mango", 60, 75, 90]

print("Original List:", items)

print("String Elements:")

for item in items:
    if isinstance(item, str):
        print(item)
