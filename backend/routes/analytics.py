from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from models.models import db, ParkingLot, ParkingSpot, Reservation, User
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from utils.cache import cache_response

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/admin/charts', methods=['GET'])
@jwt_required()
@cache_response(timeout=120, key_prefix='admin:charts')
def get_admin_charts():
    """
    Get chart data for admin dashboard
    Returns data in Chart.js compatible format
    """
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'message': 'Admin access required'}), 403
    
    # Chart 1: Spots per parking lot (Bar Chart)
    spots_per_lot = db.session.query(
        ParkingLot.name,
        func.count(ParkingSpot.id).label('spot_count')
    ).join(ParkingSpot).group_by(ParkingLot.id, ParkingLot.name).all()
    
    spots_chart = {
        'labels': [lot_name for lot_name, _ in spots_per_lot],
        'datasets': [{
            'label': 'Total Spots',
            'data': [count for _, count in spots_per_lot],
            'backgroundColor': 'rgba(54, 162, 235, 0.6)',
            'borderColor': 'rgba(54, 162, 235, 1)',
            'borderWidth': 1
        }]
    }
    
    # Chart 2: Occupancy rate over time (Line Chart)
    # Calculate occupancy for the last 7 days
    occupancy_data = []
    labels = []
    
    for i in range(6, -1, -1):
        date = datetime.utcnow().date() - timedelta(days=i)
        labels.append(date.strftime('%Y-%m-%d'))
        
        # Count active reservations on that date
        start_of_day = datetime.combine(date, datetime.min.time())
        end_of_day = datetime.combine(date, datetime.max.time())
        
        active_count = Reservation.query.filter(
            Reservation.parking_timestamp <= end_of_day,
            db.or_(
                Reservation.leaving_timestamp >= start_of_day,
                Reservation.leaving_timestamp.is_(None)
            )
        ).count()
        
        total_spots = ParkingSpot.query.count()
        occupancy_rate = (active_count / total_spots * 100) if total_spots > 0 else 0
        occupancy_data.append(round(occupancy_rate, 2))
    
    occupancy_chart = {
        'labels': labels,
        'datasets': [{
            'label': 'Occupancy Rate (%)',
            'data': occupancy_data,
            'borderColor': 'rgba(75, 192, 192, 1)',
            'backgroundColor': 'rgba(75, 192, 192, 0.2)',
            'fill': True,
            'tension': 0.4
        }]
    }

    
    # Chart 3: Reservation status distribution (Pie Chart)
    status_counts = db.session.query(
        Reservation.status,
        func.count(Reservation.id).label('count')
    ).group_by(Reservation.status).all()
    
    status_chart = {
        'labels': [status.capitalize() for status, _ in status_counts],
        'datasets': [{
            'label': 'Reservations',
            'data': [count for _, count in status_counts],
            'backgroundColor': [
                'rgba(255, 206, 86, 0.6)',  # Active - yellow
                'rgba(75, 192, 192, 0.6)',  # Completed - teal
                'rgba(255, 99, 132, 0.6)'   # Cancelled - red
            ],
            'borderColor': [
                'rgba(255, 206, 86, 1)',
                'rgba(75, 192, 192, 1)',
                'rgba(255, 99, 132, 1)'
            ],
            'borderWidth': 1
        }]
    }
    
    return jsonify({
        'spots_per_lot': spots_chart,
        'occupancy_rate': occupancy_chart,
        'reservation_status': status_chart
    }), 200



@analytics_bp.route('/user/charts', methods=['GET'])
@jwt_required()
def get_user_charts():
    """
    Get chart data for user dashboard
    Returns data in Chart.js compatible format
    """
    user_id = int(get_jwt_identity())  # Convert string to int
    
    # Chart 1: Monthly booking frequency (Bar Chart)
    # Get reservations for the last 6 months
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    
    monthly_bookings = db.session.query(
        extract('year', Reservation.parking_timestamp).label('year'),
        extract('month', Reservation.parking_timestamp).label('month'),
        func.count(Reservation.id).label('count')
    ).filter(
        Reservation.user_id == user_id,
        Reservation.parking_timestamp >= six_months_ago
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    # Create labels and data for the last 6 months
    monthly_labels = []
    monthly_data = []
    
    for i in range(5, -1, -1):
        date = datetime.utcnow() - timedelta(days=30*i)
        month_label = date.strftime('%b %Y')
        monthly_labels.append(month_label)
        
        # Find matching data
        count = 0
        for year, month, booking_count in monthly_bookings:
            if int(year) == date.year and int(month) == date.month:
                count = booking_count
                break
        monthly_data.append(count)
    
    bookings_chart = {
        'labels': monthly_labels,
        'datasets': [{
            'label': 'Bookings',
            'data': monthly_data,
            'backgroundColor': 'rgba(153, 102, 255, 0.6)',
            'borderColor': 'rgba(153, 102, 255, 1)',
            'borderWidth': 1
        }]
    }
    
    # Chart 2: Spending over time (Line Chart)
    monthly_spending = db.session.query(
        extract('year', Reservation.parking_timestamp).label('year'),
        extract('month', Reservation.parking_timestamp).label('month'),
        func.sum(Reservation.parking_cost).label('total_spent')
    ).filter(
        Reservation.user_id == user_id,
        Reservation.parking_timestamp >= six_months_ago,
        Reservation.parking_cost.isnot(None)
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    spending_labels = []
    spending_data = []
    
    for i in range(5, -1, -1):
        date = datetime.utcnow() - timedelta(days=30*i)
        month_label = date.strftime('%b %Y')
        spending_labels.append(month_label)
        
        # Find matching data
        total = 0
        for year, month, spent in monthly_spending:
            if int(year) == date.year and int(month) == date.month:
                total = float(spent) if spent else 0
                break
        spending_data.append(round(total, 2))
    
    spending_chart = {
        'labels': spending_labels,
        'datasets': [{
            'label': 'Spending ($)',
            'data': spending_data,
            'borderColor': 'rgba(255, 159, 64, 1)',
            'backgroundColor': 'rgba(255, 159, 64, 0.2)',
            'fill': True,
            'tension': 0.4
        }]
    }
    
    # Chart 3: Most frequently used parking lots (Doughnut Chart)
    favorite_lots = db.session.query(
        ParkingLot.name,
        func.count(Reservation.id).label('usage_count')
    ).join(ParkingSpot, Reservation.spot_id == ParkingSpot.id
    ).join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id
    ).filter(
        Reservation.user_id == user_id
    ).group_by(ParkingLot.id, ParkingLot.name
    ).order_by(func.count(Reservation.id).desc()
    ).limit(5).all()
    
    favorite_chart = {
        'labels': [lot_name for lot_name, _ in favorite_lots],
        'datasets': [{
            'label': 'Usage Count',
            'data': [count for _, count in favorite_lots],
            'backgroundColor': [
                'rgba(255, 99, 132, 0.6)',
                'rgba(54, 162, 235, 0.6)',
                'rgba(255, 206, 86, 0.6)',
                'rgba(75, 192, 192, 0.6)',
                'rgba(153, 102, 255, 0.6)'
            ],
            'borderColor': [
                'rgba(255, 99, 132, 1)',
                'rgba(54, 162, 235, 1)',
                'rgba(255, 206, 86, 1)',
                'rgba(75, 192, 192, 1)',
                'rgba(153, 102, 255, 1)'
            ],
            'borderWidth': 1
        }]
    }
    
    return jsonify({
        'monthly_bookings': bookings_chart,
        'spending_over_time': spending_chart,
        'favorite_lots': favorite_chart
    }), 200
