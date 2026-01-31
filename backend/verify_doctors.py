"""
Script to verify doctors data in MongoDB
"""
import os
import sys
import io
from pymongo import MongoClient
from pathlib import Path

# Set console encoding to UTF-8 for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# MongoDB connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

def verify_doctors():
    """Verify doctors in MongoDB database"""
    try:
        # Connect to MongoDB
        print("Connecting to MongoDB...")
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        doctors_col = db['doctors']
        
        print(f"✓ Connected to MongoDB: {MONGO_URI}")
        print(f"✓ Database: {MONGO_DB_NAME}")
        print()
        
        # Count doctors
        total_count = doctors_col.count_documents({})
        print(f"Total doctors in database: {total_count}")
        print()
        
        if total_count == 0:
            print("⚠ No doctors found in database!")
            return
        
        # Get all doctors
        doctors = list(doctors_col.find({}).sort('name', 1))
        
        # Group by specialty
        specialties = {}
        for doctor in doctors:
            specialty = doctor.get('specialty', 'Unknown')
            if specialty not in specialties:
                specialties[specialty] = []
            specialties[specialty].append(doctor)
        
        print("=" * 60)
        print("Doctors by Specialty")
        print("=" * 60)
        for specialty, docs in sorted(specialties.items()):
            print(f"\n{specialty}: {len(docs)} doctors")
            for doc in docs:
                name = doc.get('name', 'Unknown')
                email = doc.get('email', 'No email')
                rating = doc.get('rating', 0.0)
                print(f"  • {name} ({email}) - Rating: {rating}")
        
        print()
        print("=" * 60)
        print("Sample Doctor Document")
        print("=" * 60)
        if doctors:
            sample = doctors[0]
            # Don't show password
            sample_display = {k: v for k, v in sample.items() if k != 'password'}
            import json
            print(json.dumps(sample_display, indent=2, default=str))
        
        print()
        print("=" * 60)
        print("Database Indexes")
        print("=" * 60)
        indexes = list(doctors_col.list_indexes())
        for idx in indexes:
            print(f"  • {idx['name']}: {idx.get('key', {})}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("=" * 60)
    print("MongoDB Doctors Verification Script")
    print("=" * 60)
    print()
    verify_doctors()
    print("=" * 60)

