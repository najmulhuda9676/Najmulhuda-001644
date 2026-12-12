from datetime import date
DOCTORS = [
    dict(id=1, name='Dr. Rafiq Ahmed', department='Medicine Department', specialization='Medicine', joining_date=date.fromisoformat('2016-05-01'), consultation_fee=800, is_available=True),
    dict(id=2, name='Dr. Salma Begum', department='Medicine Department', specialization='Skin', joining_date=date.fromisoformat('2019-08-15'), consultation_fee=1000, is_available=False),
    dict(id=3, name='Dr. Tanvir Hasan', department='Child Care Department', specialization='Child', joining_date=date.fromisoformat('2014-01-10'), consultation_fee=900, is_available=True),
    dict(id=4, name='Dr. Nusrat Jahan', department='Child Care Department', specialization='Eye', joining_date=date.fromisoformat('2021-03-20'), consultation_fee=700, is_available=True),
]
