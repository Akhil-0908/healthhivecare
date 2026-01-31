"""
Admin routes for system management
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def check_admin():
    """Helper to check if current user is admin"""
    current_user_email = get_jwt_identity()
    admins = current_app.mongo['admins']
    admin = admins.find_one({
        '$or': [
            {'username': current_user_email},
            {'email': current_user_email}
        ]
    })
    return admin is not None

@admin_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    """Get system-wide statistics"""
    try:
        if not check_admin():
            return jsonify({'message': 'Admin access required'}), 403
        
        doctors_col = current_app.mongo['doctors']
        users_col = current_app.mongo['users']
        bookings_col = current_app.mongo['bookings']
        
        stats = {
            'total_doctors': doctors_col.count_documents({}),
            'total_users': users_col.count_documents({}),
            'total_appointments': bookings_col.count_documents({}),
            'pending_appointments': bookings_col.count_documents({'status': {'$in': ['pending', 'confirmed']}}),
            'completed_appointments': bookings_col.count_documents({'status': 'completed'})
        }
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    """Get all users (admin only)"""
    try:
        if not check_admin():
            return jsonify({'message': 'Admin access required'}), 403
        
        users_col = current_app.mongo['users']
        users = list(users_col.find({}).sort('created_at', -1))
        
        return jsonify({
            'users': [{
                'id': str(user['_id']),
                'email': user.get('email'),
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
                'created_at': user.get('created_at').isoformat() if user.get('created_at') else None
            } for user in users]
        }), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@admin_bp.route('/appointments', methods=['GET'])
@jwt_required()
def get_all_appointments():
    """Get all appointments (admin only)"""
    try:
        if not check_admin():
            return jsonify({'message': 'Admin access required'}), 403
        
        bookings_col = current_app.mongo['bookings']
        doctors_col = current_app.mongo['doctors']
        users_col = current_app.mongo['users']
        
        appointments = list(bookings_col.find({}).sort('created_at', -1))
        
        appointments_list = []
        for app in appointments:
            doctor = doctors_col.find_one({'_id': app.get('doctor_id')})
            patient = users_col.find_one({'_id': app.get('patient_id')})
            
            appointments_list.append({
                'id': str(app['_id']),
                'prescription_id': app.get('prescription_id'),
                'patient_name': patient.get('full_name') if patient else 'Unknown',
                'patient_email': patient.get('email') if patient else 'N/A',
                'doctor_name': doctor.get('name') if doctor else 'Unknown',
                'doctor_email': doctor.get('email') if doctor else 'N/A',
                'appointment_date': app.get('appointment_date'),
                'appointment_time': app.get('appointment_time'),
                'symptoms': app.get('symptoms', ''),
                'status': app.get('status', 'pending'),
                'queue_position': app.get('queue_position', 0),
                'created_at': app.get('created_at').isoformat() if app.get('created_at') else None
            })
        
        return jsonify({'appointments': appointments_list}), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@admin_bp.route('/doctors/<doctor_id>', methods=['DELETE'])
@jwt_required()
def delete_doctor(doctor_id):
    """Delete a doctor (admin only)"""
    try:
        if not check_admin():
            return jsonify({'message': 'Admin access required'}), 403
        
        doctors_col = current_app.mongo['doctors']
        
        try:
            doctor_obj_id = ObjectId(doctor_id)
        except:
            # Try finding by email
            result = doctors_col.delete_one({'email': doctor_id})
            if result.deleted_count > 0:
                return jsonify({'message': 'Doctor deleted successfully'}), 200
            return jsonify({'message': 'Doctor not found'}), 404
        
        result = doctors_col.delete_one({'_id': doctor_obj_id})
        if result.deleted_count > 0:
            return jsonify({'message': 'Doctor deleted successfully'}), 200
        return jsonify({'message': 'Doctor not found'}), 404
    except Exception as e:
        return jsonify({'message': str(e)}), 500




