"""
Recompute queue_position for all bookings grouped by doctor and appointment_date.
Run: python recompute_queue_positions.py
"""
import os
from pymongo import MongoClient, UpdateOne
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]
bookings = db.bookings
users = db.users

def recompute(dry_run=True):
    # Find all distinct (doctor_id, appointment_date)
    pipeline = [{
        '$match': {'patient_id': {'$in': users.distinct('_id')}}
    }, {
        '$group': {
            '_id': {'doctor_id': '$doctor_id', 'appointment_date': '$appointment_date'}
        }
    }]
    groups = list(bookings.aggregate(pipeline))
    print(f'Found {len(groups)} doctor/date groups to process')

    ops = []
    total_updated = 0
    for g in groups:
        doctor_id = g['_id']['doctor_id']
        date = g['_id']['appointment_date']
        # get bookings for this doctor/date, ordered by appointment_time then created_at
        docs = list(bookings.find({
            'doctor_id': doctor_id,
            'appointment_date': date,
            'patient_id': {'$in': users.distinct('_id')},
            'status': {'$in': ['pending', 'confirmed', 'completed']}
        }).sort([('appointment_time', 1), ('created_at', 1)]))

        for idx, doc in enumerate(docs):
            new_pos = idx + 1
            if doc.get('queue_position') != new_pos:
                ops.append(UpdateOne({'_id': doc['_id']}, {'$set': {'queue_position': new_pos}}))
                total_updated += 1

    print(f'Prepared {len(ops)} update operations (will update {total_updated} docs)')
    if dry_run:
        print('Dry run: not applying updates. Run with --apply to write changes.')
        return

    if ops:
        res = bookings.bulk_write(ops)
        print('Bulk write result:', res.bulk_api_result)
    else:
        print('No changes necessary')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true', help='Apply updates')
    args = parser.parse_args()
    recompute(dry_run=not args.apply)
