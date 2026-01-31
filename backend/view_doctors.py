"""
Script to view doctors data from MongoDB in a readable format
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

def view_all_doctors():
    """View all doctors in a table format"""
    try:
        # Connect to MongoDB
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        doctors_col = db['doctors']
        
        # Get all doctors
        doctors = list(doctors_col.find({}).sort('name', 1))
        
        if not doctors:
            print("No doctors found in database.")
            return
        
        print("=" * 120)
        print(f"DOCTORS DATABASE - Total: {len(doctors)} doctors")
        print("=" * 120)
        print()
        
        # Print table header
        print(f"{'No.':<4} {'Name':<30} {'Email':<40} {'Specialty':<20} {'Rating':<8}")
        print("-" * 120)
        
        # Print each doctor
        for idx, doctor in enumerate(doctors, 1):
            name = doctor.get('name', 'Unknown')[:28]
            email = doctor.get('email', 'No email')[:38]
            specialty = doctor.get('specialty', 'Unknown')[:18]
            rating = doctor.get('rating', 0.0)
            
            print(f"{idx:<4} {name:<30} {email:<40} {specialty:<20} {rating:<8}")
        
        print("-" * 120)
        print()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

def view_doctor_details(doctor_email=None):
    """View detailed information about a specific doctor or all doctors"""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        doctors_col = db['doctors']
        
        if doctor_email:
            doctor = doctors_col.find_one({'email': doctor_email})
            if not doctor:
                print(f"Doctor with email '{doctor_email}' not found.")
                return
            doctors = [doctor]
        else:
            doctors = list(doctors_col.find({}).sort('name', 1))
        
        if not doctors:
            print("No doctors found in database.")
            return
        
        for doctor in doctors:
            print("=" * 80)
            print("DOCTOR DETAILS")
            print("=" * 80)
            
            # Don't show password hash
            doctor_display = {k: v for k, v in doctor.items() if k != 'password'}
            
            # Format the output nicely
            print(f"ID:              {doctor_display.get('_id', 'N/A')}")
            print(f"Doctor ID:       {doctor_display.get('id', doctor_display.get('doctor_id', 'N/A'))}")
            print(f"Name:            {doctor_display.get('name', 'N/A')}")
            print(f"Email:           {doctor_display.get('email', 'N/A')}")
            print(f"Specialty:       {doctor_display.get('specialty', 'N/A')}")
            print(f"Phone:           {doctor_display.get('phone', 'N/A')}")
            print(f"Experience:      {doctor_display.get('experience', 'N/A')}")
            print(f"Rating:          {doctor_display.get('rating', 'N/A')}")
            print(f"Availability:    {doctor_display.get('availability', 'N/A')}")
            
            if 'created_at' in doctor_display:
                created = doctor_display['created_at']
                if isinstance(created, datetime):
                    print(f"Created At:      {created.strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    print(f"Created At:      {created}")
            
            print("=" * 80)
            print()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

def view_as_json():
    """View all doctors as JSON"""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        
        db = client[MONGO_DB_NAME]
        doctors_col = db['doctors']
        
        doctors = list(doctors_col.find({}).sort('name', 1))
        
        # Convert ObjectId to string and remove password
        doctors_json = []
        for doctor in doctors:
            doctor_dict = {}
            for k, v in doctor.items():
                if k == '_id':
                    doctor_dict[k] = str(v)
                elif k != 'password':
                    if isinstance(v, datetime):
                        doctor_dict[k] = v.isoformat()
                    else:
                        doctor_dict[k] = v
            doctors_json.append(doctor_dict)
        
        print(json.dumps(doctors_json, indent=2, default=str))
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='View doctors data from MongoDB')
    parser.add_argument('--table', action='store_true', help='Display as table format')
    parser.add_argument('--json', action='store_true', help='Display as JSON')
    parser.add_argument('--email', type=str, help='View details of specific doctor by email')
    parser.add_argument('--all', action='store_true', help='View all doctors with full details')
    
    args = parser.parse_args()
    
    if args.json:
        view_as_json()
    elif args.email:
        view_doctor_details(doctor_email=args.email)
    elif args.all:
        view_doctor_details()
    else:
        # Default: show table view
        view_all_doctors()
        print("\nTip: Use --all for detailed view, --json for JSON format, or --email <email> for specific doctor")

