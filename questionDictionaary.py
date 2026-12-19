
student = {
    "ID": 101,
    "Name": "Nikhil",
    "Age": 21,
    "Course": "BSc IT",
    "City": "Mumbai"
}

print("Original Dictionary:", student)

# 1. Access a value
print("Student Name:", student["Name"])

# 2. Add a new element
student["Grade"] = "A"
print("After Adding:", student)

# 3. Update a value
student["Age"] = 22
print("After Updating:", student)

# 4. Remove an element
student.pop("City")
print("After Removing:", student)

# 5. Display all keys
print("Dictionary Keys:", student.keys())
