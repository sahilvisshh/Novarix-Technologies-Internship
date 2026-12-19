import json
import csv

data = [
    {"ID": 101, "Name": "Aarav", "Marks": 85},
    {"ID": 102, "Name": "Priya", "Marks": 90}
]

with open("students.json", "w") as f:
    json.dump(data, f, indent=4)

with open("students.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)

print("Files created successfully!")
