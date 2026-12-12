from datetime import date

# Annexure-A: sample data (a Python list, no model in Job 01)
DOCTORS = [
    {'id': 1, 'name': 'Dr. Rafiq Ahmed', 'department': 'Medicine Department',
     'specialization': 'Medicine', 'joining_date': date(2016, 5, 1),
     'fee': 800, 'available': True},
    {'id': 2, 'name': 'Dr. Salma Begum', 'department': 'Medicine Department',
     'specialization': 'Skin', 'joining_date': date(2019, 8, 15),
     'fee': 1000, 'available': False},
    {'id': 3, 'name': 'Dr. Tanvir Hasan', 'department': 'Child Care Department',
     'specialization': 'Child', 'joining_date': date(2014, 1, 10),
     'fee': 900, 'available': True},
    {'id': 4, 'name': 'Dr. Nusrat Jahan', 'department': 'Child Care Department',
     'specialization': 'Eye', 'joining_date': date(2021, 3, 20),
     'fee': 700, 'available': True},
]

# URL slug -> department name
DEPARTMENTS = {
    'medicine': 'Medicine Department',
    'child-care': 'Child Care Department',
}
