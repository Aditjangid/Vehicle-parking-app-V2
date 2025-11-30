import logging
from app_factory import create_app
from models.models import db, User, ParkingLot, ParkingSpot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = create_app()


def create_admin_user():
    """
    Create default admin user if not exists.
    Ensures admin uniqueness by checking for existing admin role.
    
    Returns:
        User: The admin user object (existing or newly created)
    """
    try:
        # Check if admin exists by role (ensures uniqueness)
        admin = User.query.filter_by(role='admin').first()
        
        if not admin:
            logger.info("Creating admin user...")
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            logger.info("✓ Admin user created successfully")
            logger.info("  Username: admin")
            logger.info("  Password: admin123")
            logger.info("  Email: admin@example.com")
        else:
            logger.info("✓ Admin user already exists (username: %s)", admin.username)
        
        return admin
    
    except Exception as e:
        logger.error("Failed to create admin user: %s", str(e))
        db.session.rollback()
        raise


def create_sample_parking_lots():
    """
    Create sample parking lots for testing purposes.
    Only creates if no parking lots exist in the database.
    
    Returns:
        list: List of created ParkingLot objects
    """
    try:
        # Check if parking lots already exist
        existing_lots = ParkingLot.query.count()
        if existing_lots > 0:
            logger.info("✓ Sample parking lots already exist (%d lots found)", existing_lots)
            return []
        
        logger.info("Creating sample parking lots...")
        
        sample_lots = [
            {
                'name': 'Downtown Parking',
                'prime_location_name': 'Downtown',
                'address': '123 Main Street, City Center',
                'pin_code': '10001',
                'price_per_hour': 5.0,
                'number_of_spots': 50
            },
            {
                'name': 'Airport Parking',
                'prime_location_name': 'Airport',
                'address': '456 Airport Road, Terminal 1',
                'pin_code': '10002',
                'price_per_hour': 8.0,
                'number_of_spots': 100
            },
            {
                'name': 'Mall Parking',
                'prime_location_name': 'Shopping District',
                'address': '789 Shopping Blvd, Mall Complex',
                'pin_code': '10003',
                'price_per_hour': 3.0,
                'number_of_spots': 75
            },
            {
                'name': 'Stadium Parking',
                'prime_location_name': 'Sports Complex',
                'address': '321 Stadium Drive, Sports Arena',
                'pin_code': '10004',
                'price_per_hour': 10.0,
                'number_of_spots': 200
            }
        ]
        
        created_lots = []
        for lot_data in sample_lots:
            lot = ParkingLot(**lot_data)
            db.session.add(lot)
            db.session.flush()  # Get the lot ID
            
            # Create parking spots for this lot
            for spot_num in range(1, lot.number_of_spots + 1):
                spot = ParkingSpot(
                    lot_id=lot.id,
                    spot_number=spot_num,
                    status='A'  # Available
                )
                db.session.add(spot)
            
            created_lots.append(lot)
            logger.info("  ✓ Created '%s' with %d spots", lot.name, lot.number_of_spots)
        
        db.session.commit()
        logger.info("✓ Successfully created %d sample parking lots", len(created_lots))
        
        return created_lots
    
    except Exception as e:
        logger.error("Failed to create sample parking lots: %s", str(e))
        db.session.rollback()
        raise


def init_db(create_samples=True):
    """
    Initialize database with tables and default data.
    
    Args:
        create_samples (bool): Whether to create sample parking lots for testing
    
    Returns:
        dict: Summary of initialization results
    """
    try:
        with app.app_context():
            logger.info("=" * 60)
            logger.info("Starting database initialization...")
            logger.info("=" * 60)
            
            # Create all tables
            logger.info("Creating database tables...")
            db.create_all()
            logger.info("✓ Database tables created successfully")
            
            # Create admin user
            admin = create_admin_user()
            
            # Create sample parking lots if requested
            sample_lots = []
            if create_samples:
                sample_lots = create_sample_parking_lots()
            
            logger.info("=" * 60)
            logger.info("Database initialization completed successfully!")
            logger.info("=" * 60)
            
            return {
                'success': True,
                'admin_created': admin is not None,
                'sample_lots_created': len(sample_lots),
                'admin_username': 'admin',
                'admin_password': 'admin123'
            }
    
    except Exception as e:
        logger.error("=" * 60)
        logger.error("Database initialization FAILED!")
        logger.error("Error: %s", str(e))
        logger.error("=" * 60)
        raise


if __name__ == '__main__':
    try:
        result = init_db(create_samples=True)
        logger.info("\nYou can now start the application and login with:")
        logger.info("  Username: %s", result['admin_username'])
        logger.info("  Password: %s", result['admin_password'])
    except Exception as e:
        logger.error("Initialization failed. Please check the error messages above.")
        exit(1)
