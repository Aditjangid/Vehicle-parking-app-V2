from flask import Blueprint, jsonify
from models.models import db, ParkingSpot

parking_spots_bp = Blueprint('parking_spots', __name__)

from utils.cache import cache_response

@parking_spots_bp.route('/available', methods=['GET'])
@cache_response(timeout=60, key_prefix='available_spots')
def get_available_spots():
    """Get count of available spots per lot - cached for 1 minute"""
    # Get count of available spots per lot
    # This is a simple implementation. For high concurrency, we might need Redis.
    spots = db.session.query(ParkingSpot.lot_id, db.func.count(ParkingSpot.id))\
        .filter(ParkingSpot.status == 'A')\
        .group_by(ParkingSpot.lot_id).all()
        
    result = {lot_id: count for lot_id, count in spots}
    return jsonify(result), 200
