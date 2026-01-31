"""
List bookings with patient lookup for debugging.
Run: python list_bookings_details.py
"""
import os
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]

print('Database:', MONGO_DB_NAME)
print('Users:', db.users.count_documents({}))
print('Doctors:', db.doctors.count_documents({}))
print('Bookings:', db.bookings.count_documents({}))
print('\nListing bookings (limit 50):')

for b in db.bookings.find().limit(50):
    pid = b.get('patient_id')
    patient = db.users.find_one({'_id': pid}) if pid else None
    patient_email = patient.get('email') if patient else None
    print('---')
    print('booking _id:', b.get('_id'))
    print('prescription_id:', b.get('prescription_id'))
    print('patient_id:', pid)
    print('patient_email:', patient_email)
    print('appointment_date:', b.get('appointment_date'))
    print('appointment_time:', b.get('appointment_time'))
    print('status:', b.get('status'))
    print('queue_position:', b.get('queue_position'))
    print('medicines:', b.get('medicines'))
    print('created_at:', b.get('created_at'))

# Summary: bookings grouped by status
from collections import Counter
cnt = Counter()
for b in db.bookings.find():
    cnt[b.get('status', 'unknown')] += 1
print('\nBooking counts by status:')
for k,v in cnt.items():
    print(f'  {k}: {v}')
