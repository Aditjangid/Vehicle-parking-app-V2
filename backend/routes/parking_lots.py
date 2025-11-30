from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.models import db, ParkingLot, ParkingSpot, Reservation
from datetime import datetime

parking_lots_bp = Blueprint('parking_lots', __name__)

from utils.cache import cache_response, invalidate_parking_lots_cache
from utils.validation import validate_parking_lot_data

@parking_lots_bp.route('', methods=['GET'])
@cache_response(timeout=300, key_prefix='parking_lots')
def get_parking_lots():
    """Get all parking lots - cached for 5 minutes"""
    lots = ParkingLot.query.all()
    return jsonify([lot.to_dict() for lot in lots]), 200

@parking_lots_bp.route('/<int:id>', methods=['GET'])
@cache_response(timeout=300, key_prefix='parking_lots')
def get_parking_lot(id):
    """Get a specific parking lot - cached for 5 minutes"""
    lot = ParkingLot.query.get_or_404(id)
    return jsonify(lot.to_dict()), 200

@parking_lots_bp.route('', methods=['POST'])
@jwt_required()
def create_parking_lot():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    data = request.get_json()
    
    # Validate request data
    is_valid, error_response = validate_parking_lot_data(data, is_update=False)
    if not is_valid:
        return jsonify(error_response), 400
            
    new_lot = ParkingLot(
        name=data['name'],
        prime_location_name=data.get('prime_location_name'),
        address=data['address'],
        pin_code=data['pin_code'],
        price_per_hour=float(data['price_per_hour']),
        number_of_spots=int(data['number_of_spots'])
    )
    
    db.session.add(new_lot)
    db.session.flush() # Get ID before commit
    
    # Create parking spots
    for i in range(1, new_lot.number_of_spots + 1):
        spot = ParkingSpot(lot_id=new_lot.id, spot_number=i)
        db.session.add(spot)
        
    db.session.commit()
    
    # Invalidate parking lots cache after creation
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot created successfully', 'lot': new_lot.to_dict()}), 201

@parking_lots_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_parking_lot(id):
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    lot = ParkingLot.query.get_or_404(id)
    data = request.get_json()
    
    # Validate request data (is_update=True allows partial updates)
    is_valid, error_response = validate_parking_lot_data(data, is_update=True)
    if not is_valid:
        return jsonify(error_response), 400
    
    if 'name' in data: lot.name = data['name']
    if 'prime_location_name' in data: lot.prime_location_name = data['prime_location_name']
    if 'address' in data: lot.address = data['address']
    if 'pin_code' in data: lot.pin_code = data['pin_code']
    if 'price_per_hour' in data: lot.price_per_hour = float(data['price_per_hour'])
    
    # Handle number of spots change with validation
    if 'number_of_spots' in data:
        new_count = int(data['number_of_spots'])
        current_count = lot.number_of_spots
        
        # Validate positive number
        if new_count <= 0:
            return jsonify({
                'message': 'Number of spots must be a positive integer',
                'error_code': 'INVALID_SPOT_COUNT',
                'details': {
                    'field': 'number_of_spots',
                    'value': new_count,
                    'reason': 'Must be greater than 0'
                }
            }), 400
        
        if new_count > current_count:
            # Add new spots
            for i in range(current_count + 1, new_count + 1):
                spot = ParkingSpot(lot_id=lot.id, spot_number=i)
                db.session.add(spot)
            lot.number_of_spots = new_count
            
        elif new_count < current_count:
            # Validate that spots being removed are all available
            spots_to_remove = ParkingSpot.query.filter_by(lot_id=lot.id).filter(
                ParkingSpot.spot_number > new_count
            ).all()
            
            occupied_spots = [spot for spot in spots_to_remove if spot.status == 'O']
            
            if occupied_spots:
                occupied_count = len(occupied_spots)
                spot_numbers = [spot.spot_number for spot in occupied_spots]
                return jsonify({
                    'message': f'Cannot decrease spot count: {occupied_count} spot(s) to be removed are currently occupied',
                    'error_code': 'OCCUPIED_SPOTS_IN_REMOVAL_RANGE',
                    'details': {
                        'current_count': current_count,
                        'requested_count': new_count,
                        'occupied_count': occupied_count,
                        'occupied_spot_numbers': spot_numbers,
                        'lot_name': lot.name
                    }
                }), 409
            
            # All spots to be removed are available, proceed with deletion
            for spot in spots_to_remove:
                db.session.delete(spot)
            lot.number_of_spots = new_count

    db.session.commit()
    
    # Invalidate parking lots cache after update
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot updated successfully', 'lot': lot.to_dict()}), 200

@parking_lots_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_parking_lot(id):
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
        
    lot = ParkingLot.query.get_or_404(id)
    
    # Check if all spots are available (status 'A')
    occupied_spots = ParkingSpot.query.filter_by(lot_id=id, status='O').all()
    if occupied_spots:
        occupied_count = len(occupied_spots)
        spot_numbers = [spot.spot_number for spot in occupied_spots]
        return jsonify({
            'message': f'Cannot delete parking lot: {occupied_count} spot(s) are currently occupied',
            'error_code': 'OCCUPIED_SPOTS_EXIST',
            'details': {
                'occupied_count': occupied_count,
                'occupied_spot_numbers': spot_numbers,
                'lot_name': lot.name
            }
        }), 409
        
    db.session.delete(lot)
    db.session.commit()
    
    # Invalidate parking lots cache after deletion
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot deleted successfully'}), 200
