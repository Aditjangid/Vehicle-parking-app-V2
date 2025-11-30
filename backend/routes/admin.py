from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from models.models import db, User, ParkingLot, ParkingSpot, Reservation
from sqlalchemy import func
from utils.cache import cache_response

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
@cache_response(timeout=120, key_prefix='admin:stats')
def get_dashboard_stats():
    """Get admin dashboard statistics - cached for 2 minutes"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    total_users = User.query.count()
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    active_reservations = Reservation.query.filter_by(status='active').count()
    
    return jsonify({
        'total_users': total_users,
        'total_lots': total_lots,
        'total_spots': total_spots,
        'occupied_spots': occupied_spots,
        'active_reservations': active_reservations
    }), 200

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    users = User.query.filter(User.role != 'admin').all()
    return jsonify([user.to_dict() for user in users]), 200

@admin_bp.route('/spots', methods=['GET'])
@jwt_required()
def get_all_spots_status():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    # Optimized query with proper joins to get all data in one query
    # Left outer join to include spots without active reservations
    spots_query = db.session.query(
        ParkingSpot.id,
        ParkingSpot.lot_id,
        ParkingSpot.spot_number,
        ParkingSpot.status,
        ParkingLot.name.label('lot_name'),
        User.username.label('occupied_by'),
        Reservation.parking_timestamp
    ).join(
        ParkingLot, ParkingSpot.lot_id == ParkingLot.id
    ).outerjoin(
        Reservation, 
        db.and_(
            Reservation.spot_id == ParkingSpot.id,
            Reservation.status == 'active'
        )
    ).outerjoin(
        User, Reservation.user_id == User.id
    ).all()
    
    result = []
    for spot in spots_query:
        spot_data = {
            'id': spot.id,
            'lot_id': spot.lot_id,
            'spot_number': spot.spot_number,
            'status': spot.status,
            'lot_name': spot.lot_name
        }
        
        # Include username and parking timestamp for occupied spots
        if spot.status == 'O' and spot.occupied_by:
            spot_data['occupied_by'] = spot.occupied_by
            spot_data['parking_timestamp'] = spot.parking_timestamp.isoformat() if spot.parking_timestamp else None
        
        result.append(spot_data)
        
    return jsonify(result), 200
