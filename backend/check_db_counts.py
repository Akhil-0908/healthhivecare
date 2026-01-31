"""
Print counts for users, doctors, bookings collections.
Run: python check_db_counts.py
"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

print('Database:', MONGO_DB_NAME)
print('Users count:', db.users.count_documents({}))
print('Doctors count:', db.doctors.count_documents({}))
print('Bookings count:', db.bookings.count_documents({}))

# Show any bookings with missing patient
orphan_count = 0
for b in db.bookings.find({}, {'_id':1, 'patient_id':1, 'prescription_id':1}):
    pid = b.get('patient_id')
    if pid and db.users.find_one({'_id': pid}) is None:
        orphan_count += 1
print('Orphaned bookings (patient not found):', orphan_count)
