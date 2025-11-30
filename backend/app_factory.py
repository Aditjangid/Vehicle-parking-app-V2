from flask import Flask, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models.models import db

def create_app():
    app = Flask(__name__, 
                template_folder='../frontend/templates',
                static_folder='../frontend/static')
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    CORS(app)
    JWTManager(app)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.parking_lots import parking_lots_bp
    from routes.admin import admin_bp
    from routes.reservations import reservations_bp
    from routes.parking_spots import parking_spots_bp
    from routes.export import export_bp
    from routes.analytics import analytics_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(parking_lots_bp, url_prefix='/api/parking-lots')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(reservations_bp, url_prefix='/api/reservations')
    app.register_blueprint(parking_spots_bp, url_prefix='/api/parking-spots')
    app.register_blueprint(export_bp, url_prefix='/api/export')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')

    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def index(path):
        return render_template('index.html')

    return app
