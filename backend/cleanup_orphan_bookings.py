"""
Cleanup script to remove orphaned bookings (bookings that reference non-existent user accounts).
Run this manually when you have removed patient accounts and want to purge their bookings.
"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv()

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]
bookings = db['bookings']
users = db['users']

def cleanup_orphan_bookings(dry_run=True):
    # Find bookings where patient_id does not match any user _id
    all_user_ids = set(users.distinct('_id'))
    total = bookings.count_documents({})
    print(f"Total bookings in DB: {total}")

    orphans = []
    for b in bookings.find({}, {'_id': 1, 'patient_id': 1, 'prescription_id': 1}):
        pid = b.get('patient_id')
        if pid not in all_user_ids:
            orphans.append(b)

    print(f"Found {len(orphans)} orphaned booking(s)")
    if len(orphans) == 0:
        return

    if dry_run:
        print("Dry run: the following bookings would be removed:")
        for o in orphans:
            print(f" - _id: {o.get('_id')} , prescription_id: {o.get('prescription_id')}, patient_id: {o.get('patient_id')}")
        print("Run with dry_run=False to actually delete them.")
        return

    # Delete orphaned bookings
    ids = [o['_id'] for o in orphans]
    result = bookings.delete_many({'_id': {'$in': ids}})
    print(f"Deleted {result.deleted_count} orphaned bookings")

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Cleanup orphaned bookings')
    parser.add_argument('--apply', action='store_true', help='Actually delete orphaned bookings')
    args = parser.parse_args()
    cleanup_orphan_bookings(dry_run=not args.apply)
