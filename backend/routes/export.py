from flask import Blueprint, jsonify, send_from_directory, current_app, abort
import os
import re
from flask_jwt_extended import jwt_required, get_jwt_identity
from tasks.tasks import export_user_history
from celery.result import AsyncResult
from celery_config import celery

export_bp = Blueprint('export', __name__)

@export_bp.route('/csv', methods=['POST'])
@jwt_required()
def trigger_export():
    """
    Trigger CSV export for the authenticated user.
    
    Returns:
        202: Export task started successfully with task_id
    """
    user_id = int(get_jwt_identity())  # Convert string to int
    task = export_user_history.delay(user_id)
    return jsonify({
        'message': 'Export started successfully',
        'task_id': task.id,
        'status': 'processing'
    }), 202

@export_bp.route('/status/<task_id>', methods=['GET'])
@jwt_required()
def get_task_status(task_id):
    """
    Get the status of a CSV export task.
    
    Requirements: 8.5
    - Check task status in Celery result backend
    - Return task state and result/error information
    - Provide download filename when task is complete
    
    Args:
        task_id: Celery task ID
        
    Returns:
        200: Task status information
        {
            'task_id': str,
            'status': 'PENDING'|'STARTED'|'SUCCESS'|'FAILURE',
            'result': str (filename if success),
            'error': str (error message if failure)
        }
    """
    try:
        # Get task result from Celery
        task_result = AsyncResult(task_id, app=celery)
        
        response = {
            'task_id': task_id,
            'status': task_result.state
        }
        
        if task_result.state == 'SUCCESS':
            # Task completed successfully, result is the filename
            response['result'] = task_result.result
            response['message'] = 'Export completed successfully'
        elif task_result.state == 'FAILURE':
            # Task failed, include error information
            response['error'] = str(task_result.info)
            response['message'] = 'Export failed'
        elif task_result.state == 'PENDING':
            response['message'] = 'Export is queued'
        elif task_result.state == 'STARTED':
            response['message'] = 'Export is processing'
        else:
            response['message'] = f'Export status: {task_result.state}'
        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"Error checking task status {task_id}: {str(e)}")
        return jsonify({
            'error': 'Failed to check task status',
            'message': str(e)
        }), 500

@export_bp.route('/download/<filename>', methods=['GET'])
@jwt_required()
def download_export(filename):
    """
    Download CSV export file for authenticated user.
    
    Requirements: 8.6
    - Verifies user owns the export file
    - Serves CSV file for download
    - Prevents unauthorized access to other users' exports
    
    Args:
        filename: Name of the CSV file to download
        
    Returns:
        200: CSV file download
        403: User doesn't own the file
        404: File not found
        400: Invalid filename format
    """
    try:
        # Get authenticated user ID
        user_id = int(get_jwt_identity())  # Convert string to int
        
        # Validate filename format to prevent directory traversal attacks
        # Expected format: parking_history_{user_id}_{timestamp}.csv
        if not re.match(r'^parking_history_\d+_\d{8}_\d{6}\.csv$', filename):
            return jsonify({
                'error': 'Invalid filename format',
                'message': 'The requested file format is not valid'
            }), 400
        
        # Extract user_id from filename to verify ownership
        # Format: parking_history_{user_id}_{timestamp}.csv
        try:
            file_user_id = int(filename.split('_')[2])
        except (IndexError, ValueError):
            return jsonify({
                'error': 'Invalid filename',
                'message': 'Could not parse user ID from filename'
            }), 400
        
        # Verify user owns this export file (Requirement 8.6)
        if file_user_id != user_id:
            return jsonify({
                'error': 'Unauthorized',
                'message': 'You do not have permission to access this file'
            }), 403
        
        # Construct path to exports directory
        exports_dir = os.path.join(current_app.static_folder, 'exports')
        filepath = os.path.join(exports_dir, filename)
        
        # Check if file exists
        if not os.path.exists(filepath):
            return jsonify({
                'error': 'File not found',
                'message': 'The requested export file does not exist or has been deleted'
            }), 404
        
        # Serve the file for download
        return send_from_directory(
            exports_dir,
            filename,
            as_attachment=True,
            download_name=f'parking_history_{user_id}.csv'  # User-friendly download name
        )
        
    except Exception as e:
        print(f"Error downloading export file {filename}: {str(e)}")
        return jsonify({
            'error': 'Download failed',
            'message': 'An error occurred while downloading the file'
        }), 500
