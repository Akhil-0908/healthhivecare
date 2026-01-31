from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
import bcrypt
import json
from bson import ObjectId
from datetime import datetime
import json

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    try:
        current_user_email = get_jwt_identity()
        doctors = current_app.mongo['doctors']
        doctor = doctors.find_one({'email': current_user_email})
        
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404
        
        return jsonify({'doctor': {
            'id': str(doctor['_id']),
            'email': doctor.get('email'),
            'name': doctor.get('name'),
            'specialty': doctor.get('specialty'),
            'phone': doctor.get('phone'),
            'experience': doctor.get('experience'),
            'rating': doctor.get('rating', 0.0),
            'availability': doctor.get('availability'),
        }}), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@doctor_bp.route('/queue', methods=['GET'])
@jwt_required()
def get_patient_queue():
    try:
        current_user_email = get_jwt_identity()
        doctors = current_app.mongo['doctors']
        bookings = current_app.mongo['bookings']
        users = current_app.mongo['users']
        doctor = doctors.find_one({'email': current_user_email})
        
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404
        
        # Get appointments for this doctor (only pending/confirmed by default)
        appointments = list(bookings.find({
            'doctor_id': doctor['_id'],
            'status': {'$in': ['pending', 'confirmed']}
        }))
        
        # Group appointments by date
        appointments_by_date = {}
        for app in appointments:
            date = app.get('appointment_date')
            if date not in appointments_by_date:
                appointments_by_date[date] = []
            appointments_by_date[date].append(app)
        
        # Process each date's appointments
        appointments_list = []
        for date, day_appointments in appointments_by_date.items():
            # Sort by appointment time
            day_appointments.sort(key=lambda a: a.get('appointment_time', ''))
            
            # Process appointments for this date
            current_position = 1
            for app in day_appointments:
                patient = users.find_one({'_id': app.get('patient_id')})
                if not patient:
                    # skip bookings whose patient account no longer exists
                    continue
                
                patient_email = patient.get('email')
                appointments_list.append({
                    'id': str(app['_id']),
                    'prescription_id': app.get('prescription_id'),
                    'patient_id': str(app.get('patient_id')) if app.get('patient_id') else None,
                    'patient_email': patient_email,
                    'doctor_id': str(app.get('doctor_id')) if app.get('doctor_id') else None,
                    'appointment_date': app.get('appointment_date'),
                    'appointment_time': app.get('appointment_time'),
                    'symptoms': app.get('symptoms'),
                    'status': app.get('status'),
                    'medicines': app.get('medicines', []),
                    'notes': app.get('notes'),
                    'queue_position': current_position,
                    'created_at': app.get('created_at').isoformat() if app.get('created_at') else None,
                    'updated_at': app.get('updated_at').isoformat() if app.get('updated_at') else None,
                })
                current_position += 1

        # Ensure queue positions are consistent: if stored queue_position missing, derive from list order
        for idx, item in enumerate(appointments_list):
            if not item.get('queue_position'):
                item['queue_position'] = idx + 1

        return jsonify({'appointments': appointments_list}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Schedule management
@doctor_bp.route('/schedule', methods=['POST', 'DELETE'])
@jwt_required()
def manage_schedule():
    try:
        current_user_email = get_jwt_identity()
        data = request.get_json()
        doctors = current_app.mongo['doctors']
        doctor = doctors.find_one({'email': current_user_email})
        
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404

        # Initialize availability if not present
        if not doctor.get('availability'):
            doctor['availability'] = []

        availability = doctor.get('availability', [])
        
        if request.method == 'POST':
            # Add new time slot
            new_slot = {
                'day': data.get('day'),
                'slot': data.get('slot')
            }
            
            # Check if day exists
            day_schedule = next((x for x in availability if x['day'] == data['day']), None)
            if day_schedule:
                if 'slots' not in day_schedule:
                    day_schedule['slots'] = []
                day_schedule['slots'].append(data['slot'])
            else:
                availability.append({
                    'day': data['day'],
                    'slots': [data['slot']]
                })

        elif request.method == 'DELETE':
            # Remove time slot
            day_schedule = next((x for x in availability if x['day'] == data['day']), None)
            if day_schedule and 'slots' in day_schedule:
                day_schedule['slots'] = [
                    slot for slot in day_schedule['slots'] 
                    if slot['start'] != data['slot']['start'] or slot['end'] != data['slot']['end']
                ]

        # Update doctor's availability
        doctors.update_one(
            {'email': current_user_email},
            {'$set': {'availability': availability}}
        )
        
        return jsonify({'message': 'Schedule updated successfully', 'availability': availability}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Break time management
@doctor_bp.route('/break-time', methods=['POST'])
@jwt_required()
def set_break_time():
    try:
        current_user_email = get_jwt_identity()
        data = request.get_json()
        doctors = current_app.mongo['doctors']
        
        # Update break time
        doctors.update_one(
            {'email': current_user_email},
            {'$set': {'breakTime': {
                'start': data.get('start'),
                'end': data.get('end')
            }}}
        )
        
        return jsonify({'message': 'Break time updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# Settings management
@doctor_bp.route('/settings', methods=['POST'])
@jwt_required()
def update_settings():
    try:
        current_user_email = get_jwt_identity()
        data = request.get_json()
        doctors = current_app.mongo['doctors']
        
        # Update settings
        update_data = {}
        if 'appointmentDuration' in data:
            update_data['appointmentDuration'] = data['appointmentDuration']
            
        doctors.update_one(
            {'email': current_user_email},
            {'$set': update_data}
        )
        
        return jsonify({'message': 'Settings updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@doctor_bp.route('/prescriptions', methods=['GET'])
@jwt_required()
def get_completed_prescriptions():
    try:
        current_user_email = get_jwt_identity()
        doctors = current_app.mongo['doctors']
        bookings = current_app.mongo['bookings']
        users = current_app.mongo['users']
        doctor = doctors.find_one({'email': current_user_email})
        
        if not doctor:
            return jsonify({'message': 'Doctor not found'}), 404
        
        # Get all completed appointments for this doctor
        appointments = list(bookings.find({
            'doctor_id': doctor['_id'],
            'status': 'completed'  # Only get completed appointments
        }))
        
        # Process appointments
        appointments_list = []
        for app in appointments:
            patient = users.find_one({'_id': app.get('patient_id')})
            if not patient:
                continue  # Skip if patient no longer exists
                
            appointments_list.append({
                'id': str(app['_id']),
                'prescription_id': app.get('prescription_id'),
                'patient_id': str(app.get('patient_id')) if app.get('patient_id') else None,
                'patient_email': patient.get('email'),
                'doctor_id': str(app.get('doctor_id')) if app.get('doctor_id') else None,
                'doctor_name': doctor.get('name'),
                'appointment_date': app.get('appointment_date'),
                'appointment_time': app.get('appointment_time'),
                'symptoms': app.get('symptoms'),
                'status': app.get('status'),
                'medicines': app.get('medicines', []),
                'notes': app.get('notes'),
                'created_at': app.get('created_at').isoformat() if app.get('created_at') else None,
                'updated_at': app.get('updated_at').isoformat() if app.get('updated_at') else None,
            })
        
        # Sort by date and time, most recent first
        appointments_list.sort(key=lambda x: (x['appointment_date'], x['appointment_time']), reverse=True)
        
        return jsonify({'appointments': appointments_list}), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@doctor_bp.route('/prescribe/<booking_id>', methods=['POST'])
@jwt_required()
def prescribe_medicines(booking_id):
    try:
        data = request.get_json()
        bookings = current_app.mongo['bookings']
        try:
            booking_obj_id = ObjectId(booking_id)
        except Exception:
            return jsonify({'message': 'Invalid booking_id'}), 400
        booking = bookings.find_one({'_id': booking_obj_id})
        if not booking:
            return jsonify({'message': 'Booking not found'}), 404
        
        # Update booking with medicines
        update_doc = {
            '$set': {
                'medicines': data.get('medicines', []),
                'notes': data.get('notes', ''),
                'status': 'completed',
                'updated_at': datetime.utcnow()
            }
        }
        bookings.update_one({'_id': booking_obj_id}, update_doc)
        updated = bookings.find_one({'_id': booking_obj_id})
        
        return jsonify({
            'message': 'Prescription completed successfully',
            'booking': {
                'id': str(updated['_id']),
                'prescription_id': updated.get('prescription_id'),
                'patient_id': str(updated.get('patient_id')) if updated.get('patient_id') else None,
                'doctor_id': str(updated.get('doctor_id')) if updated.get('doctor_id') else None,
                'appointment_date': updated.get('appointment_date'),
                'appointment_time': updated.get('appointment_time'),
                'symptoms': updated.get('symptoms'),
                'status': updated.get('status'),
                'medicines': updated.get('medicines', []),
                'notes': updated.get('notes'),
                'created_at': updated.get('created_at').isoformat() if updated.get('created_at') else None,
                'updated_at': updated.get('updated_at').isoformat() if updated.get('updated_at') else None,
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500
