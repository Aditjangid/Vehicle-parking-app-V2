"""
Celery Worker Configuration with Flask App Context

This module configures the Celery worker to properly integrate with Flask,
ensuring that all Celery tasks have access to the Flask application context
and database connections.

Requirements: 10.1
- Provides Flask app context to all Celery tasks
- Ensures database connections work within tasks
- Adds proper initialization and error handling
"""

from celery_config import celery
from app_factory import create_app
from celery import signals
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_celery_with_flask_context():
    """
    Initialize Celery with Flask application context.
    
    This function creates a Flask app instance and configures Celery
    to automatically push the Flask app context for all tasks.
    
    Returns:
        tuple: (celery_instance, flask_app)
    """
    try:
        # Create Flask application instance
        flask_app = create_app()
        logger.info("Flask application created successfully")
        
        # Update Celery configuration with Flask app config
        # Filter out Celery-specific config to avoid conflicts (they're already set in celery_config.py)
        flask_config = {
            key: value for key, value in flask_app.config.items()
            if not key.startswith('CELERY_')
        }
        celery.conf.update(flask_config)
        
        # Store Flask app in Celery for context management
        celery.flask_app = flask_app
        
        # Create a custom task base class that provides Flask app context
        class ContextTask(celery.Task):
            """
            Custom Celery Task class that ensures Flask app context
            is available for all task executions.
            """
            
            def __call__(self, *args, **kwargs):
                """
                Execute task within Flask application context.
                
                This ensures that database connections, configuration,
                and other Flask resources are available to the task.
                """
                with flask_app.app_context():
                    try:
                        logger.debug(f"Executing task {self.name} with Flask context")
                        return self.run(*args, **kwargs)
                    except Exception as e:
                        logger.error(f"Task {self.name} failed: {str(e)}", exc_info=True)
                        raise
        
        # Set the custom task class as the base for all Celery tasks
        celery.Task = ContextTask
        
        logger.info("Celery configured with Flask app context successfully")
        return celery, flask_app
        
    except Exception as e:
        logger.error(f"Failed to initialize Celery with Flask context: {str(e)}", exc_info=True)
        raise


# Initialize Celery with Flask context
try:
    celery, app = init_celery_with_flask_context()
    logger.info("Celery worker initialization complete")
    logger.info(f"Database URI: {app.config.get('SQLALCHEMY_DATABASE_URI')}")
    logger.info(f"Celery Broker: {app.config.get('CELERY_BROKER_URL')}")
    
    # Import tasks after Celery is configured to ensure they use the context
    from tasks import tasks
    logger.info("Celery tasks imported and registered")
    
except Exception as init_error:
    logger.critical(f"Critical error during Celery worker initialization: {str(init_error)}", exc_info=True)
    raise


# Celery worker startup event
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """
    Event handler called after Celery is configured.
    Can be used for additional setup or validation.
    """
    logger.info("Celery periodic tasks configured")
    logger.info(f"Beat schedule: {sender.conf.beat_schedule}")


# Celery worker ready event
@signals.worker_ready.connect
def worker_ready_handler(sender, **kwargs):
    """
    Event handler called when worker is ready to accept tasks.
    """
    logger.info("Celery worker is ready to accept tasks")


# Celery worker shutdown event
@signals.worker_shutdown.connect
def worker_shutdown_handler(sender, **kwargs):
    """
    Event handler called when worker is shutting down.
    Ensures proper cleanup of resources.
    """
    logger.info("Celery worker is shutting down")
    try:
        # Cleanup can be added here if needed
        logger.info("Celery worker shutdown complete")
    except Exception as e:
        logger.error(f"Error during worker shutdown: {str(e)}", exc_info=True)
