"""
Script to seed MongoDB with doctors data from doctors.json
Run this once to populate the database with initial doctor data
"""
import json
import os
import sys
import bcrypt
from pymongo import MongoClient
from pathlib import Path
from datetime import datetime

# Add parent directory to path to import from backend
backend_dir = Path(__file__).parent
parent_dir = backend_dir.parent
sys.path.insert(0, str(backend_dir))

# MongoDB connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

def create_indexes(doctors_col):
    """Create indexes for better query performance"""
    try:
        # Create unique index on email
        doctors_col.create_index('email', unique=True)
        print("  ✓ Created unique index on 'email'")
        
        # Create index on specialty for faster filtering
        doctors_col.create_index('specialty')
        print("  ✓ Created index on 'specialty'")
        
        # Create index on name for search
        doctors_col.create_index('name')
        print("  ✓ Created index on 'name'")
    except Exception as e:
        print(f"  ⚠ Warning: Could not create indexes: {e}")

def seed_doctors(clear_existing=False, auto_confirm=False):
    """
    Seed the doctors collection with data from doctors.json
    
    Args:
        clear_existing: If True, clear all existing doctors before seeding
        auto_confirm: If True, skip confirmation prompts
    """
    # Set console encoding to UTF-8 for Windows
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    try:
        # Connect to MongoDB
        print("Connecting to MongoDB...")
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        
        # Test connection
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        doctors_col = db['doctors']
        
        print(f"✓ Connected to MongoDB: {MONGO_URI}")
        print(f"✓ Database: {MONGO_DB_NAME}")
        print()
        
        # Create indexes
        print("Creating indexes...")
        create_indexes(doctors_col)
        print()
        
        # Load doctors data
        json_path = parent_dir / 'doctors.json'
        if not json_path.exists():
            print(f"❌ Error: {json_path} not found")
            print(f"   Please ensure doctors.json exists in the project root directory")
            return False
        
        print(f"Loading doctors from: {json_path}")
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        doctors_list = data.get('doctors', [])
        if not doctors_list:
            print("❌ Error: No doctors found in doctors.json")
            return False
        
        print(f"✓ Found {len(doctors_list)} doctors in JSON file")
        print()
        
        # Check if doctors already exist
        existing_count = doctors_col.count_documents({})
        if existing_count > 0:
            print(f"⚠ Warning: {existing_count} doctors already exist in the database")
            
            if clear_existing:
                if not auto_confirm:
                    response = input("Are you sure you want to delete all existing doctors? (yes/no): ")
                    if response.lower() != 'yes':
                        print("Cancelled. Exiting...")
                        return False
                
                result = doctors_col.delete_many({})
                print(f"✓ Deleted {result.deleted_count} existing doctors")
                print()
            else:
                print("Proceeding to add remaining doctors (skipping duplicates)...")
                print()
        
        # Insert doctors
        inserted = 0
        skipped = 0
        errors = 0
        
        print("Inserting doctors...")
        print("-" * 60)
        
        for idx, doctor_data in enumerate(doctors_list, 1):
            try:
                # Store the original ID as doctor_id field (MongoDB will create _id automatically)
                doctor_id = doctor_data.get('id', f'DOC{idx:03d}')
                
                # Check if doctor already exists by email
                existing = doctors_col.find_one({'email': doctor_data.get('email')})
                if existing:
                    print(f"[{idx:2d}/{len(doctors_list)}] ⏭ Skipping {doctor_data.get('name', 'Unknown')} (email already exists)")
                    skipped += 1
                    continue
                
                # Prepare doctor document
                doctor_doc = {
                    'doctor_id': doctor_id,  # Store original ID
                    'name': doctor_data.get('name', ''),
                    'email': doctor_data.get('email', ''),
                    'specialty': doctor_data.get('specialty', ''),
                    'phone': doctor_data.get('phone', ''),
                    'experience': doctor_data.get('experience', ''),
                    'rating': float(doctor_data.get('rating', 0.0)),
                    'availability': doctor_data.get('availability', ''),
                    'created_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
                
                # Hash password
                password = doctor_data.get('password', 'doc123')
                hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                doctor_doc['password'] = hashed_password
                
                # Validate required fields
                if not doctor_doc.get('email') or not doctor_doc.get('name'):
                    print(f"[{idx:2d}/{len(doctors_list)}] ❌ Skipping {doctor_doc.get('name', 'Unknown')} (missing email or name)")
                    errors += 1
                    continue
                
                # Insert doctor
                doctors_col.insert_one(doctor_doc)
                print(f"[{idx:2d}/{len(doctors_list)}] ✓ Added {doctor_doc['name']} ({doctor_doc['email']})")
                inserted += 1
                
            except Exception as e:
                print(f"[{idx:2d}/{len(doctors_list)}] ❌ Error adding {doctor_data.get('name', 'Unknown')}: {str(e)}")
                errors += 1
                continue
        
        print("-" * 60)
        print()
        print("=" * 60)
        print("Seeding Summary")
        print("=" * 60)
        print(f"  ✓ Inserted: {inserted} doctors")
        if skipped > 0:
            print(f"  ⏭ Skipped: {skipped} doctors (already exist)")
        if errors > 0:
            print(f"  ❌ Errors: {errors} doctors")
        print(f"  📊 Total in database: {doctors_col.count_documents({})}")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ Error connecting to MongoDB: {e}")
        print()
        print("Please ensure:")
        print("  1. MongoDB is running")
        print("  2. MONGO_URI is correct (default: mongodb://localhost:27017)")
        print("  3. You have network access to MongoDB")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Seed MongoDB with doctors data from doctors.json')
    parser.add_argument('--clear', action='store_true', help='Clear all existing doctors before seeding')
    parser.add_argument('--yes', action='store_true', help='Skip confirmation prompts')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("MongoDB Doctors Seeding Script")
    print("=" * 60)
    print()
    
    success = seed_doctors(clear_existing=args.clear, auto_confirm=args.yes)
    
    if success:
        print()
        print("✓ Seeding completed successfully!")
    else:
        print()
        print("❌ Seeding failed. Please check the errors above.")
        sys.exit(1)

