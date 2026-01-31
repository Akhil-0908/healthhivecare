"""
Script to create admin account in MongoDB
Run this once to set up admin credentials
"""
import os
import sys
import io
import bcrypt
from pymongo import MongoClient
from datetime import datetime

# Set console encoding to UTF-8 for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# MongoDB connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

def create_admin(username='admin', email='admin@smarthealthcare.com', password='admin123'):
    """Create admin account in MongoDB"""
    try:
        # Connect to MongoDB
        print("Connecting to MongoDB...")
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        admins_col = db['admins']
        
        print(f"✓ Connected to MongoDB: {MONGO_URI}")
        print(f"✓ Database: {MONGO_DB_NAME}")
        print()
        
        # Check if admin already exists
        existing = admins_col.find_one({
            '$or': [
                {'username': username},
                {'email': email}
            ]
        })
        
        if existing:
            print(f"⚠ Admin already exists!")
            print(f"  Username: {existing.get('username')}")
            print(f"  Email: {existing.get('email')}")
            response = input("\nDo you want to update the password? (yes/no): ")
            if response.lower() != 'yes':
                print("Cancelled.")
                return
            # Update password
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            admins_col.update_one(
                {'_id': existing['_id']},
                {'$set': {
                    'password': hashed_password,
                    'updated_at': datetime.utcnow()
                }}
            )
            print(f"✓ Password updated for admin: {username}")
            return
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Create admin document
        admin_doc = {
            'username': username,
            'email': email,
            'password': hashed_password,
            'role': 'admin',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert admin
        result = admins_col.insert_one(admin_doc)
        
        # Create unique index on username and email
        try:
            admins_col.create_index('username', unique=True)
            admins_col.create_index('email', unique=True)
            print("✓ Created indexes on username and email")
        except:
            pass
        
        print()
        print("=" * 60)
        print("Admin Account Created Successfully!")
        print("=" * 60)
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print()
        print("⚠ IMPORTANT: Change the password after first login!")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Create admin account in MongoDB')
    parser.add_argument('--username', type=str, default='admin', help='Admin username (default: admin)')
    parser.add_argument('--email', type=str, default='admin@smarthealthcare.com', help='Admin email (default: admin@smarthealthcare.com)')
    parser.add_argument('--password', type=str, default='admin123', help='Admin password (default: admin123)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Create Admin Account")
    print("=" * 60)
    print()
    
    create_admin(args.username, args.email, args.password)





