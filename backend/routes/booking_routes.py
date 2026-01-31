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
        # Get all appointments for this doctor on this date
        day_appointments = list(bookings_col.find({
            'doctor_id': doctor_obj_id,
            'appointment_date': data['appointment_date'],
            'status': {'$in': ['pending', 'confirmed']}
        }).sort('appointment_time', 1))  # Sort by appointment time

        # Calculate position based on time slots, skipping appointments with missing patients
        queue_position = 1
        for appt in day_appointments:
            patient = users_col.find_one({'_id': appt.get('patient_id')})
            if patient and appt['appointment_time'] <= data['appointment_time']:
                queue_position += 1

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
                'patient_id': str(booking_doc['patient_id']),
                'doctor_id': str(booking_doc['doctor_id']),
                'doctor_name': doctor.get('name'),
                'appointment_date': booking_doc['appointment_date'],
                'appointment_time': booking_doc['appointment_time'],
                'symptoms': booking_doc['symptoms'],
                'status': booking_doc['status'],
                'medicines': booking_doc['medicines'],
                'notes': booking_doc['notes'],
                'created_at': booking_doc['created_at'].isoformat(),
                'updated_at': booking_doc['updated_at'].isoformat(),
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
        # Optional: sort by date desc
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

        # Get today's date in YYYY-MM-DD format
        date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # Get ALL appointments for today (including completed, pending, confirmed)
        # Remove status filter to get all appointments for accurate statistics
        appointments = list(bookings_col.find({
            'doctor_id': doctor['_id'],
            'appointment_date': date
        }))
        
        # Sort by appointment time
        appointments.sort(key=lambda a: a.get('appointment_time', ''))
        
        # Collect all patient IDs for batch lookup (filter out None values)
        patient_ids = []
        for app in appointments:
            patient_id = app.get('patient_id')
            if patient_id:
                try:
                    # Ensure it's a valid ObjectId
                    if not isinstance(patient_id, ObjectId):
                        patient_id = ObjectId(patient_id)
                    patient_ids.append(patient_id)
                except (TypeError, ValueError):
                    # Skip invalid patient IDs
                    continue
        
        # Batch fetch all patients at once for better performance
        patients_dict = {}
        if patient_ids:
            try:
                patients = list(users_col.find({'_id': {'$in': patient_ids}}))
                for patient in patients:
                    patients_dict[patient['_id']] = patient
            except Exception as e:
                # Log error but continue - we'll use 'Unknown' for patient names
                current_app.logger.error(f"Error fetching patients: {str(e)}")
        
        # Build appointments list with patient names
        appointments_list = []
        for app in appointments:
            patient = patients_dict.get(app.get('patient_id'))
            patient_name = 'Unknown'
            if patient:
                patient_name = patient.get('full_name') or patient.get('name', 'Unknown')
            
            appointments_list.append({
                'id': str(app['_id']),
                'prescription_id': app.get('prescription_id'),
                'patient_name': patient_name,
                'appointment_time': app.get('appointment_time'),
                'symptoms': app.get('symptoms', ''),
                'status': app.get('status', 'pending'),
                'queue_position': app.get('queue_position', 0),
            })
        
        return jsonify({
            'appointments': appointments_list
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500