from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token
import bcrypt
from datetime import datetime
from bson import ObjectId

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register_user():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ('email', 'password', 'full_name')):
            return jsonify({'message': 'Missing required fields'}), 400
        
        users = current_app.mongo['users']
        # Check if user already exists
        if users.find_one({'email': data['email']}):
            return jsonify({'message': 'User already exists'}), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Create new user document
        user_doc = {
            'email': data['email'],
            'password': hashed_password,
            'full_name': data['full_name'],
            'first_name': data.get('first_name', ''),
            'last_name': data.get('last_name', ''),
            'phone': data.get('phone'),
            'date_of_birth': data.get('date_of_birth'),
            'gender': data.get('gender'),
            'address': data.get('address'),
            'city': data.get('city'),
            'state': data.get('state'),
            'zip_code': data.get('zip_code'),
            'blood_group': data.get('blood_group'),
            'emergency_contact': data.get('emergency_contact'),
            'emergency_phone': data.get('emergency_phone'),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = users.insert_one(user_doc)
        user_doc['_id'] = str(result.inserted_id)
        
        # Create access token with string subject (email) and role as additional claim
        access_token = create_access_token(identity=user_doc['email'], additional_claims={'role': 'user'})
        
        return jsonify({
            'message': 'User registered successfully',
            'user': {
                'id': user_doc['_id'],
                'email': user_doc['email'],
                'full_name': user_doc['full_name'],
                'first_name': user_doc.get('first_name'),
                'last_name': user_doc.get('last_name'),
                'phone': user_doc.get('phone'),
                'date_of_birth': user_doc.get('date_of_birth'),
                'gender': user_doc.get('gender'),
                'address': user_doc.get('address'),
                'city': user_doc.get('city'),
                'state': user_doc.get('state'),
                'zip_code': user_doc.get('zip_code'),
                'blood_group': user_doc.get('blood_group'),
                'emergency_contact': user_doc.get('emergency_contact'),
                'emergency_phone': user_doc.get('emergency_phone'),
                'created_at': user_doc['created_at'].isoformat()
            },
            'access_token': access_token
        }), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@auth_bp.route('/register-doctor', methods=['POST'])
def register_doctor():
    """Register a new doctor - can be called from admin panel or API"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'name', 'specialty']
        if not data or not all(k in data for k in required_fields):
            return jsonify({'message': f'Missing required fields. Required: {", ".join(required_fields)}'}), 400
        
        doctors = current_app.mongo['doctors']
        
        # Check if doctor already exists
        if doctors.find_one({'email': data['email']}):
            return jsonify({'message': 'Doctor with this email already exists'}), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Generate doctor ID if not provided
        doctor_id = data.get('doctor_id')
        if not doctor_id:
            # Get the last doctor ID and increment
            last_doctor = doctors.find_one(sort=[('doctor_id', -1)])
            if last_doctor and last_doctor.get('doctor_id'):
                last_id = last_doctor['doctor_id']
                if last_id.startswith('DOC'):
                    try:
                        num = int(last_id[3:])
                        doctor_id = f'DOC{num+1:03d}'
                    except:
                        doctor_id = 'DOC019'  # Fallback
                else:
                    doctor_id = 'DOC019'
            else:
                doctor_id = 'DOC001'
        
        # Create new doctor document
        doctor_doc = {
            'doctor_id': doctor_id,
            'name': data['name'],
            'email': data['email'],
            'password': hashed_password,
            'specialty': data['specialty'],
            'phone': data.get('phone', ''),
            'experience': data.get('experience', ''),
            'rating': float(data.get('rating', 0.0)),
            'availability': data.get('availability', ''),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert doctor
        result = doctors.insert_one(doctor_doc)
        doctor_doc['_id'] = str(result.inserted_id)
        
        # Remove password from response
        doctor_response = {k: v for k, v in doctor_doc.items() if k != 'password'}
        
        return jsonify({
            'message': 'Doctor registered successfully',
            'doctor': doctor_response
        }), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        role = data.get('role', 'user')  # user, doctor, admin
        
        if not data or not all(k in data for k in ('email', 'password')):
            return jsonify({'message': 'Missing required fields'}), 400
        
        users = current_app.mongo['users']
        doctors = current_app.mongo['doctors']
        admins = current_app.mongo['admins']
        
        if role == 'admin':
            # Admin login - check username or email
            admin = admins.find_one({
                '$or': [
                    {'username': data['email']},
                    {'email': data['email']}
                ]
            })
            if not admin or not bcrypt.checkpw(data['password'].encode('utf-8'), admin['password'].encode('utf-8')):
                return jsonify({'message': 'Invalid admin credentials'}), 401
            user_data = {
                'id': str(admin['_id']),
                'username': admin.get('username'),
                'email': admin.get('email'),
                'role': 'admin',
            }
            user_type = 'admin'
        elif role == 'user':
            user = users.find_one({'email': data['email']})
            if not user or not bcrypt.checkpw(data['password'].encode('utf-8'), user['password'].encode('utf-8')):
                return jsonify({'message': 'Invalid credentials'}), 401
            user_data = {
                'id': str(user['_id']),
                'email': user['email'],
                'full_name': user.get('full_name'),
                'first_name': user.get('first_name'),
                'last_name': user.get('last_name'),
                'phone': user.get('phone'),
                'date_of_birth': user.get('date_of_birth'),
                'gender': user.get('gender'),
                'address': user.get('address'),
                'city': user.get('city'),
                'state': user.get('state'),
                'zip_code': user.get('zip_code'),
                'blood_group': user.get('blood_group'),
                'emergency_contact': user.get('emergency_contact'),
                'emergency_phone': user.get('emergency_phone'),
            }
            user_type = 'user'
        elif role == 'doctor':
            doctor = doctors.find_one({'email': data['email']})
            if not doctor or not bcrypt.checkpw(data['password'].encode('utf-8'), doctor['password'].encode('utf-8')):
                return jsonify({'message': 'Invalid credentials'}), 401
            user_data = {
                'id': str(doctor['_id']),
                'email': doctor['email'],
                'name': doctor.get('name'),
                'specialty': doctor.get('specialty'),
                'phone': doctor.get('phone'),
                'experience': doctor.get('experience'),
                'rating': doctor.get('rating', 0.0),
                'availability': doctor.get('availability'),
            }
            user_type = 'doctor'
        else:
            return jsonify({'message': 'Invalid role'}), 400
        
        # Create access token with string subject (email) and role as additional claim
        access_token = create_access_token(identity=data['email'], additional_claims={'role': user_type})
        
        return jsonify({
            'message': 'Login successful',
            'user': user_data,
            'access_token': access_token,
            'role': user_type
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500
