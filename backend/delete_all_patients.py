"""
Delete all patient user documents from the `users` collection.
This will NOT touch the `doctors` collection.
Run: python delete_all_patients.py
"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]
users = db['users']

count_before = users.count_documents({})
print(f"Users before deletion: {count_before}")
if count_before == 0:
    print("No users to delete.")
else:
    res = users.delete_many({})
    print(f"Deleted {res.deleted_count} user(s)")

# Show remaining counts
print(f"Users after deletion: {users.count_documents({})}")
