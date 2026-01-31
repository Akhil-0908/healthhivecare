from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import json
from bson import ObjectId

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/doctors', methods=['GET'])
def get_doctors():
    try:
        specialty = request.args.get('specialty')
        doctors_col = current_app.mongo['doctors']
        query = {}
        if specialty:
            query['specialty'] = specialty
        doctors = list(doctors_col.find(query))
        return jsonify({
            'doctors': [{
                'id': str(doc['_id']),
                'name': doc.get('name'),
                'specialty': doc.get('specialty'),
                'experience': doc.get('experience'),
                'rating': doc.get('rating', 0.0),
                'availability': doc.get('availability'),
            } for doc in doctors]
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@booking_bp.route('/create', methods=['POST'])
@jwt_required()
def create_booking():
    try:
        data = request.get_json()
        current_user_email = get_jwt_identity()
        users_col = current_app.mongo['users']
        doctors_col = current_app.mongo['doctors']
        bookings_col = current_app.mongo['bookings']

        user = users_col.find_one({'email': current_user_email})
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Validate required fields
        if not all(k in data for k in ('doctor_id', 'appointment_date', 'appointment_time', 'symptoms')):
            return jsonify({'message': 'Missing required fields'}), 400
        
        # Ensure doctor exists
        try:
            doctor_obj_id = ObjectId(data['doctor_id'])
        except Exception:
            return jsonify({'message': 'Invalid doctor_id'}), 400
        doctor = doctors_col.find_one({'_id': doctor_obj_id})
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404

        # Check for existing appointments at the same time
        existing = bookings_col.find_one({
            'doctor_id': doctor_obj_id,
            'appointment_date': data['appointment_date'],
            'appointment_time': data['appointment_time'],
            'status': {'$in': ['pending', 'confirmed']}
        })
        if existing:
            return jsonify({'message': 'This time slot is already booked'}), 400

        # Calculate queue position for the day
        queue_position = bookings_col.count_documents({
            'doctor_id': doctor_obj_id,
            'appointment_date': data['appointment_date'],
            'status': {'$in': ['pending', 'confirmed']}
        }) + 1

        # Generate prescription ID
        prescription_id = f"RX-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create booking document
        booking_doc = {
            'prescription_id': prescription_id,
            'patient_id': user['_id'],
            'doctor_id': doctor_obj_id,
            'appointment_date': data['appointment_date'],
            'appointment_time': data['appointment_time'],
            'symptoms': data['symptoms'],
            'status': 'pending',
            'queue_position': queue_position,
            'medicines': [],
            'notes': '',
            'prescription_viewed': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = bookings_col.insert_one(booking_doc)
        booking_doc['_id'] = result.inserted_id
        
        return jsonify({
            'message': 'Appointment booked successfully',
            'booking': {
                'id': str(booking_doc['_id']),
                'prescription_id': booking_doc['prescription_id'],
                'appointment_date': booking_doc['appointment_date'],
                'appointment_time': booking_doc['appointment_time'],
                'symptoms': booking_doc['symptoms'],
                'status': booking_doc['status'],
                'queue_position': booking_doc['queue_position'],
                'doctor_name': doctor.get('name'),
                'created_at': booking_doc['created_at'].isoformat(),
            }
        }), 201
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@booking_bp.route('/my-appointments', methods=['GET'])
@jwt_required()
def get_my_appointments():
    try:
        current_user_email = get_jwt_identity()
        users_col = current_app.mongo['users']
        bookings_col = current_app.mongo['bookings']
        doctors_col = current_app.mongo['doctors']
        user = users_col.find_one({'email': current_user_email})

        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        appointments = list(bookings_col.find({'patient_id': user['_id']}))
        # Sort by date and time
        appointments.sort(key=lambda a: (a.get('appointment_date', ''), a.get('appointment_time', '')), reverse=True)
        
        return jsonify({
            'appointments': [{
                'id': str(app['_id']),
                'prescription_id': app.get('prescription_id'),
                'doctor_name': (doctors_col.find_one({'_id': app.get('doctor_id')}) or {}).get('name'),
                'appointment_date': app.get('appointment_date'),
                'appointment_time': app.get('appointment_time'),
                'symptoms': app.get('symptoms'),
                'status': app.get('status'),
                'queue_position': app.get('queue_position'),
                'medicines': app.get('medicines', []),
                'notes': app.get('notes'),
                'prescription_viewed': app.get('prescription_viewed', False),
                'created_at': app.get('created_at').isoformat() if app.get('created_at') else None,
            } for app in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@booking_bp.route('/doctor-appointments', methods=['GET'])
@jwt_required()
def get_doctor_appointments():
    try:
        current_user_email = get_jwt_identity()
        doctors_col = current_app.mongo['doctors']
        bookings_col = current_app.mongo['bookings']
        users_col = current_app.mongo['users']
        
        doctor = doctors_col.find_one({'email': current_user_email})
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404

        date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # Get appointments for the specified date
        appointments = list(bookings_col.find({
            'doctor_id': doctor['_id'],
            'appointment_date': date,
            'status': {'$in': ['pending', 'confirmed']}
        }))
        
        # Sort by appointment time
        appointments.sort(key=lambda a: a.get('appointment_time', ''))
        
        return jsonify({
            'appointments': [{
                'id': str(app['_id']),
                'prescription_id': app.get('prescription_id'),
                'patient_name': (users_col.find_one({'_id': app.get('patient_id')}) or {}).get('full_name'),
                'appointment_time': app.get('appointment_time'),
                'symptoms': app.get('symptoms'),
                'status': app.get('status'),
                'queue_position': app.get('queue_position'),
            } for app in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@booking_bp.route('/update-prescription', methods=['POST'])
@jwt_required()
def update_prescription():
    try:
        data = request.get_json()
        current_user_email = get_jwt_identity()
        doctors_col = current_app.mongo['doctors']
        bookings_col = current_app.mongo['bookings']
        
        doctor = doctors_col.find_one({'email': current_user_email})
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404

        if not all(k in data for k in ('booking_id', 'medicines', 'notes')):
            return jsonify({'message': 'Missing required fields'}), 400

        booking_id = ObjectId(data['booking_id'])
        booking = bookings_col.find_one({'_id': booking_id, 'doctor_id': doctor['_id']})
        if not booking:
            return jsonify({'message': 'Booking not found'}), 404

        # Update prescription
        bookings_col.update_one(
            {'_id': booking_id},
            {
                '$set': {
                    'medicines': data['medicines'],
                    'notes': data['notes'],
                    'status': 'completed',
                    'updated_at': datetime.utcnow(),
                    'prescription_viewed': False
                }
            }
        )

        return jsonify({'message': 'Prescription updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@booking_bp.route('/mark-prescription-viewed', methods=['POST'])
@jwt_required()
def mark_prescription_viewed():
    try:
        data = request.get_json()
        current_user_email = get_jwt_identity()
        users_col = current_app.mongo['users']
        bookings_col = current_app.mongo['bookings']
        
        user = users_col.find_one({'email': current_user_email})
        if not user:
            return jsonify({'message': 'User not found'}), 404

        if 'booking_id' not in data:
            return jsonify({'message': 'Missing booking_id'}), 400

        booking_id = ObjectId(data['booking_id'])
        booking = bookings_col.find_one({'_id': booking_id, 'patient_id': user['_id']})
        if not booking:
            return jsonify({'message': 'Booking not found'}), 404

        # Mark prescription as viewed
        bookings_col.update_one(
            {'_id': booking_id},
            {'$set': {'prescription_viewed': True}}
        )

        return jsonify({'message': 'Prescription marked as viewed'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500