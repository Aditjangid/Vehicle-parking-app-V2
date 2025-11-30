from celery import Celery
from celery.schedules import crontab
from config import Config

def make_celery(app_name=__name__):
    return Celery(app_name, 
                  broker=Config.CELERY_BROKER_URL,
                  backend=Config.CELERY_RESULT_BACKEND)

celery = make_celery()

# Configure Celery Beat Schedule
# Requirements: 10.2, 10.3, 10.4, 10.5
celery.conf.beat_schedule = {
    # Daily reminders at 6 PM every day (Requirement 10.2)
    'send-daily-reminders': {
        'task': 'tasks.tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),  # 6 PM daily
        'options': {
            'expires': 3600,  # Task expires after 1 hour if not executed
        }
    },
    # Monthly reports on 1st of month at 9 AM (Requirement 10.3)
    'generate-monthly-reports': {
        'task': 'tasks.tasks.generate_monthly_report',
        'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of month, 9 AM
        'options': {
            'expires': 7200,  # Task expires after 2 hours if not executed
        }
    },
}

# Configure task routing (Requirement 10.4)
celery.conf.task_routes = {
    'tasks.tasks.send_daily_reminders': {'queue': 'scheduled'},
    'tasks.tasks.generate_monthly_report': {'queue': 'scheduled'},
    'tasks.tasks.export_user_history': {'queue': 'exports'},
}

# Configure retry policies (Requirement 10.5)
celery.conf.task_annotations = {
    'tasks.tasks.send_daily_reminders': {
        'rate_limit': '10/m',  # Max 10 executions per minute
        'max_retries': 3,
        'default_retry_delay': 300,  # 5 minutes between retries
    },
    'tasks.tasks.generate_monthly_report': {
        'rate_limit': '5/m',  # Max 5 executions per minute
        'max_retries': 3,
        'default_retry_delay': 600,  # 10 minutes between retries
    },
    'tasks.tasks.export_user_history': {
        'rate_limit': '20/m',  # Max 20 exports per minute
        'max_retries': 2,
        'default_retry_delay': 60,  # 1 minute between retries
    },
}

# Additional Celery configuration
celery.conf.update(
    # Timezone configuration
    timezone='UTC',
    enable_utc=True,
    
    # Task execution settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    
    # Task result settings
    result_expires=3600,  # Results expire after 1 hour
    
    # Worker settings
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    
    # Beat scheduler settings
    beat_scheduler='celery.beat:PersistentScheduler',
)
