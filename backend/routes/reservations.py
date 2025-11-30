from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.models import db, Reservation, ParkingSpot, ParkingLot
from datetime import datetime
from utils.cache import invalidate_available_spots_cache, invalidate_stats_cache, cache_response
from utils.validation import validate_reservation_data

reservations_bp = Blueprint('reservations', __name__)

@reservations_bp.route('', methods=['POST'])
@jwt_required()
def create_reservation():
    user_id = int(get_jwt_identity())  # Convert string to int
    data = request.get_json()
    
    # Validate request data
    is_valid, error_response = validate_reservation_data(data)
    if not is_valid:
        return jsonify(error_response), 400
    
    lot_id = data.get('lot_id')
    
    # Validate that the parking lot exists
    lot = ParkingLot.query.get(lot_id)
    if not lot:
        return jsonify({
            'message': 'Parking lot not found',
            'error_code': 'LOT_NOT_FOUND',
            'details': {
                'field': 'lot_id',
                'value': lot_id,
                'reason': 'No parking lot exists with this ID'
            }
        }), 404
        
    # Find first available spot in the lot
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()
    
    if not spot:
        return jsonify({
            'message': 'No available spots in this lot',
            'error_code': 'NO_AVAILABLE_SPOTS',
            'details': {
                'lot_id': lot_id,
                'lot_name': lot.name,
                'reason': 'All spots are currently occupied'
            }
        }), 400
        
    # Create reservation
    reservation = Reservation(
        spot_id=spot.id,
        user_id=user_id,
        status='active'
    )
    
    # Update spot status
    spot.status = 'O' # Mark as occupied immediately upon booking for simplicity
    # In a real app, we might have a 'Reserved' state before 'Occupied'
    
    db.session.add(reservation)
    db.session.commit()
    
    # Invalidate available spots cache and stats cache
    invalidate_available_spots_cache(lot_id)
    invalidate_stats_cache()
    
    return jsonify({
        'message': 'Reservation created successfully',
        'reservation': reservation.to_dict(),
        'spot': spot.to_dict()
    }), 201

@reservations_bp.route('/my', methods=['GET'])
@jwt_required()
@cache_response(timeout=300, key_prefix='user:stats')
def get_my_reservations():
    """Get user's reservations - cached for 5 minutes"""
    user_id = int(get_jwt_identity())  # Convert string to int
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_timestamp.desc()).all()
    
    result = []
    for res in reservations:
        res_data = res.to_dict()
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        res_data['lot_name'] = lot.name
        res_data['spot_number'] = spot.spot_number
        res_data['price_per_hour'] = lot.price_per_hour
        result.append(res_data)
        
    return jsonify(result), 200

@reservations_bp.route('/<int:id>/release', methods=['PUT'])
@jwt_required()
def release_spot(id):
    user_id = int(get_jwt_identity())  # Convert string to int
    reservation = Reservation.query.get_or_404(id)
    
    if reservation.user_id != user_id:
        return jsonify({'message': 'Unauthorized'}), 403
        
    if reservation.status != 'active':
        return jsonify({'message': 'Reservation is not active'}), 400
        
    # Calculate cost
    leaving_time = datetime.utcnow()
    duration = leaving_time - reservation.parking_timestamp
    hours = duration.total_seconds() / 3600
    
    spot = ParkingSpot.query.get(reservation.spot_id)
    lot = ParkingLot.query.get(spot.lot_id)
    
    # Minimum 1 hour charge or pro-rated? Let's do ceiling for simplicity or just float
    cost = round(hours * lot.price_per_hour, 2)
    if cost < lot.price_per_hour: # Minimum charge 1 hour?
         cost = lot.price_per_hour # Optional policy
    
    reservation.leaving_timestamp = leaving_time
    reservation.parking_cost = cost
    reservation.status = 'completed'
    
    # Free up the spot
    spot.status = 'A'
    
    db.session.commit()
    
    # Invalidate available spots cache and stats cache
    invalidate_available_spots_cache(lot.id)
    invalidate_stats_cache()
    
    return jsonify({
        'message': 'Spot released successfully',
        'reservation': reservation.to_dict()
    }), 200
