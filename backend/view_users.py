"""
Script to view users data from MongoDB in a readable format
"""
import os
import sys
import io
import json
from pymongo import MongoClient
from datetime import datetime

# Set console encoding to UTF-8 for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# MongoDB connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'smarthealthcare')

def view_all_users():
    """View all users in a table format"""
    try:
        # Connect to MongoDB
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        users_col = db['users']
        
        # Get all users
        users = list(users_col.find({}).sort('created_at', -1))
        
        if not users:
            print("No users found in database.")
            return
        
        print("=" * 140)
        print(f"USERS DATABASE - Total: {len(users)} users")
        print("=" * 140)
        print()
        
        # Print table header
        print(f"{'No.':<4} {'Name':<25} {'Email':<35} {'Phone':<15} {'Gender':<10} {'City':<15} {'Registered':<12}")
        print("-" * 140)
        
        # Print each user
        for idx, user in enumerate(users, 1):
            name = user.get('full_name', 'Unknown')[:23]
            email = user.get('email', 'No email')[:33]
            phone = user.get('phone', 'N/A')[:13]
            gender = user.get('gender', 'N/A')[:8]
            city = user.get('city', 'N/A')[:13]
            created = user.get('created_at')
            if isinstance(created, datetime):
                registered = created.strftime('%Y-%m-%d')
            else:
                registered = 'N/A'
            
            print(f"{idx:<4} {name:<25} {email:<35} {phone:<15} {gender:<10} {city:<15} {registered:<12}")
        
        print("-" * 140)
        print()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

def view_user_details(user_email=None):
    """View detailed information about a specific user or all users"""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        users_col = db['users']
        
        if user_email:
            user = users_col.find_one({'email': user_email})
            if not user:
                print(f"User with email '{user_email}' not found.")
                return
            users = [user]
        else:
            users = list(users_col.find({}).sort('created_at', -1))
        
        if not users:
            print("No users found in database.")
            return
        
        for user in users:
            print("=" * 80)
            print("USER DETAILS")
            print("=" * 80)
            
            # Don't show password hash
            user_display = {k: v for k, v in user.items() if k != 'password'}
            
            # Format the output nicely
            print(f"ID:                    {user_display.get('_id', 'N/A')}")
            print(f"Full Name:             {user_display.get('full_name', 'N/A')}")
            print(f"First Name:            {user_display.get('first_name', 'N/A')}")
            print(f"Last Name:             {user_display.get('last_name', 'N/A')}")
            print(f"Email:                 {user_display.get('email', 'N/A')}")
            print(f"Phone:                 {user_display.get('phone', 'N/A')}")
            print(f"Date of Birth:         {user_display.get('date_of_birth', 'N/A')}")
            print(f"Gender:                {user_display.get('gender', 'N/A')}")
            print(f"Address:               {user_display.get('address', 'N/A')}")
            print(f"City:                  {user_display.get('city', 'N/A')}")
            print(f"State:                 {user_display.get('state', 'N/A')}")
            print(f"Zip Code:              {user_display.get('zip_code', 'N/A')}")
            print(f"Blood Group:           {user_display.get('blood_group', 'N/A')}")
            print(f"Emergency Contact:     {user_display.get('emergency_contact', 'N/A')}")
            print(f"Emergency Phone:       {user_display.get('emergency_phone', 'N/A')}")
            
            if 'created_at' in user_display:
                created = user_display['created_at']
                if isinstance(created, datetime):
                    print(f"Created At:            {created.strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    print(f"Created At:            {created}")
            
            if 'updated_at' in user_display:
                updated = user_display['updated_at']
                if isinstance(updated, datetime):
                    print(f"Updated At:            {updated.strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    print(f"Updated At:            {updated}")
            
            print("=" * 80)
            print()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

def view_as_json():
    """View all users as JSON"""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        users_col = db['users']
        
        users = list(users_col.find({}).sort('created_at', -1))
        
        # Convert ObjectId to string and remove password
        users_json = []
        for user in users:
            user_dict = {}
            for k, v in user.items():
                if k == '_id':
                    user_dict[k] = str(v)
                elif k != 'password':
                    if isinstance(v, datetime):
                        user_dict[k] = v.isoformat()
                    else:
                        user_dict[k] = v
            users_json.append(user_dict)
        
        print(json.dumps(users_json, indent=2, default=str))
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='View users data from MongoDB')
    parser.add_argument('--table', action='store_true', help='Display as table format')
    parser.add_argument('--json', action='store_true', help='Display as JSON')
    parser.add_argument('--email', type=str, help='View details of specific user by email')
    parser.add_argument('--all', action='store_true', help='View all users with full details')
    
    args = parser.parse_args()
    
    if args.json:
        view_as_json()
    elif args.email:
        view_user_details(user_email=args.email)
    elif args.all:
        view_user_details()
    else:
        # Default: show table view
        view_all_users()
        print("\nTip: Use --all for detailed view, --json for JSON format, or --email <email> for specific user")

