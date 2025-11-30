from celery_config import celery
from models.models import db, User, Reservation, ParkingSpot, ParkingLot
from datetime import datetime, timedelta
import csv
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# App context will be provided by the worker


@celery.task
def send_daily_reminders():
    """
    Sends daily reminders to users who haven't booked in the last 24+ hours.
    
    Requirements: 6.1, 6.2, 6.3, 6.5
    - Identifies users who have not made a reservation in the last 24 hours
    - Sends notification via email or webhook
    - Includes user's name and call-to-action
    - Logs execution status and errors
    """
    try:
        print("Running daily reminder task...")
        
        # Calculate the 24-hour threshold
        threshold_time = datetime.utcnow() - timedelta(hours=24)
        
        # Query all non-admin users
        users = User.query.filter(User.role != 'admin').all()
        
        reminders_sent = 0
        errors = 0
        
        for user in users:
            try:
                # Get the most recent reservation for this user
                last_reservation = Reservation.query.filter_by(user_id=user.id)\
                    .order_by(Reservation.parking_timestamp.desc())\
                    .first()
                
                should_remind = False
                
                if not last_reservation:
                    # User has never made a reservation
                    should_remind = True
                    print(f"User {user.username} (ID: {user.id}) has no reservations")
                elif last_reservation.parking_timestamp < threshold_time:
                    # Last reservation was more than 24 hours ago
                    should_remind = True
                    hours_since = (datetime.utcnow() - last_reservation.parking_timestamp).total_seconds() / 3600
                    print(f"User {user.username} (ID: {user.id}) last booked {hours_since:.1f} hours ago")
                
                if should_remind:
                    # Prepare reminder message with user's name and call-to-action
                    subject = "Daily Parking Reminder - Book Your Spot Today!"
                    body = f"""Hello {user.username},

We noticed you haven't booked a parking spot recently. Don't forget to reserve your spot for today or tomorrow!

Book now to ensure you have a convenient parking space when you need it.

Best regards,
Vehicle Parking App Team"""
                    
                    send_email(user.email, subject, body)
                    reminders_sent += 1
                    print(f"Reminder sent to {user.username} ({user.email})")
                    
            except Exception as user_error:
                errors += 1
                print(f"Error processing user {user.id}: {str(user_error)}")
                # Continue processing other users even if one fails
                continue
        
        result_message = f"Daily reminders task completed. Sent: {reminders_sent}, Errors: {errors}"
        print(result_message)
        return result_message
        
    except Exception as e:
        error_message = f"Daily reminders task failed: {str(e)}"
        print(error_message)
        raise  # Re-raise to mark task as failed in Celery

@celery.task
def generate_monthly_report():
    """
    Generates a monthly activity report for each user and emails it.
    
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7
    - Executes on the first day of each month
    - Includes total bookings for the previous month
    - Includes total amount spent on parking
    - Includes the most frequently used parking lot
    - Formats report as HTML
    - Sends via email to user's registered email address
    - Processes all non-admin users
    """
    try:
        print("Running monthly report task...")
        
        # Calculate previous month and year
        now = datetime.utcnow()
        if now.month == 1:
            previous_month = 12
            previous_year = now.year - 1
        else:
            previous_month = now.month - 1
            previous_year = now.year
        
        # Get month name for display
        from calendar import month_name
        month_display = f"{month_name[previous_month]} {previous_year}"
        
        # Query all non-admin users
        users = User.query.filter(User.role != 'admin').all()
        
        reports_sent = 0
        errors = 0
        
        for user in users:
            try:
                # Get reservations for the previous month
                reservations = Reservation.query.filter(
                    Reservation.user_id == user.id,
                    db.extract('month', Reservation.parking_timestamp) == previous_month,
                    db.extract('year', Reservation.parking_timestamp) == previous_year
                ).all()
                
                # Calculate statistics
                total_bookings = len(reservations)
                total_spent = sum(r.parking_cost or 0 for r in reservations)
                
                # Calculate total hours parked
                total_hours = 0
                for r in reservations:
                    if r.leaving_timestamp:
                        duration = (r.leaving_timestamp - r.parking_timestamp).total_seconds() / 3600
                        total_hours += duration
                
                # Find most frequently used parking lot
                most_used_lot = "N/A"
                if reservations:
                    lot_usage = {}
                    for r in reservations:
                        spot = ParkingSpot.query.get(r.spot_id)
                        if spot:
                            lot = ParkingLot.query.get(spot.lot_id)
                            if lot:
                                lot_name = lot.name
                                lot_usage[lot_name] = lot_usage.get(lot_name, 0) + 1
                    
                    if lot_usage:
                        most_used_lot = max(lot_usage, key=lot_usage.get)
                
                # Calculate average cost per booking
                average_cost_per_booking = total_spent / total_bookings if total_bookings > 0 else 0
                
                # Generate comprehensive HTML report
                html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background-color: #007bff;
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 5px;
        }}
        .content {{
            background-color: #f8f9fa;
            padding: 20px;
            margin-top: 20px;
            border-radius: 5px;
        }}
        .stat-box {{
            background-color: white;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #007bff;
            border-radius: 3px;
        }}
        .stat-label {{
            font-weight: bold;
            color: #666;
            font-size: 14px;
        }}
        .stat-value {{
            font-size: 24px;
            color: #007bff;
            margin-top: 5px;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            color: #666;
            font-size: 12px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #007bff;
            color: white;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Monthly Parking Report</h1>
        <p>{month_display}</p>
    </div>
    
    <div class="content">
        <p>Dear {user.username},</p>
        <p>Here is your parking activity summary for {month_display}:</p>
        
        <div class="stat-box">
            <div class="stat-label">Total Bookings</div>
            <div class="stat-value">{total_bookings}</div>
        </div>
        
        <div class="stat-box">
            <div class="stat-label">Total Amount Spent</div>
            <div class="stat-value">${total_spent:.2f}</div>
        </div>
        
        <div class="stat-box">
            <div class="stat-label">Total Hours Parked</div>
            <div class="stat-value">{total_hours:.1f} hours</div>
        </div>
        
        <div class="stat-box">
            <div class="stat-label">Most Frequently Used Parking Lot</div>
            <div class="stat-value" style="font-size: 18px;">{most_used_lot}</div>
        </div>
        
        <div class="stat-box">
            <div class="stat-label">Average Cost Per Booking</div>
            <div class="stat-value">${average_cost_per_booking:.2f}</div>
        </div>
        
        <p style="margin-top: 20px;">Thank you for using Vehicle Parking App! We appreciate your continued business.</p>
    </div>
    
    <div class="footer">
        <p>This is an automated monthly report from Vehicle Parking App.</p>
        <p>If you have any questions, please contact our support team.</p>
    </div>
</body>
</html>
"""
                
                # Send report via email
                subject = f"Monthly Parking Report - {month_display}"
                send_email(user.email, subject, html_content, is_html=True)
                
                reports_sent += 1
                print(f"Monthly report sent to {user.username} ({user.email})")
                print(f"  - Bookings: {total_bookings}, Spent: ${total_spent:.2f}, Most used: {most_used_lot}")
                
            except Exception as user_error:
                errors += 1
                print(f"Error generating report for user {user.id}: {str(user_error)}")
                # Continue processing other users even if one fails
                continue
        
        result_message = f"Monthly reports task completed. Sent: {reports_sent}, Errors: {errors}"
        print(result_message)
        return result_message
        
    except Exception as e:
        error_message = f"Monthly reports task failed: {str(e)}"
        print(error_message)
        raise  # Re-raise to mark task as failed in Celery

@celery.task
def export_user_history(user_id):
    """
    Exports user's reservation history to CSV asynchronously.
    
    Requirements: 8.1, 8.2, 8.3, 8.4, 8.5
    - Retrieves all reservations for the user
    - Generates CSV with all required columns
    - Creates exports directory if it doesn't exist
    - Notifies user when export is complete
    
    Args:
        user_id: ID of the user requesting the export
        
    Returns:
        filename: Name of the generated CSV file
    """
    try:
        print(f"Starting CSV export for user {user_id}...")
        
        # Retrieve user
        user = User.query.get(user_id)
        if not user:
            error_msg = f"User {user_id} not found"
            print(error_msg)
            raise ValueError(error_msg)
        
        # Retrieve all reservations for the user
        reservations = Reservation.query.filter_by(user_id=user_id)\
            .order_by(Reservation.parking_timestamp.desc())\
            .all()
        
        print(f"Found {len(reservations)} reservations for user {user.username}")
        
        # Generate unique filename with timestamp
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"parking_history_{user_id}_{timestamp}.csv"
        
        # Determine export directory path
        # Since we're in a Celery task, we need to construct the path relative to the backend
        exports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend', 'static', 'exports')
        
        # Create exports directory if it doesn't exist
        os.makedirs(exports_dir, exist_ok=True)
        print(f"Exports directory ensured at: {exports_dir}")
        
        filepath = os.path.join(exports_dir, filename)
        
        # Generate CSV with all required columns
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            # Define all required columns as per Requirements 8.3
            fieldnames = [
                'Reservation ID',
                'Lot Name',
                'Spot Number',
                'Parking Timestamp',
                'Leaving Timestamp',
                'Cost',
                'Status'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            
            # Write reservation data
            for reservation in reservations:
                try:
                    # Get related spot and lot information
                    spot = ParkingSpot.query.get(reservation.spot_id)
                    lot = None
                    lot_name = 'Unknown'
                    spot_number = 'N/A'
                    
                    if spot:
                        spot_number = spot.spot_number
                        lot = ParkingLot.query.get(spot.lot_id)
                        if lot:
                            lot_name = lot.name
                    
                    # Format timestamps for CSV
                    parking_time = reservation.parking_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.parking_timestamp else ''
                    leaving_time = reservation.leaving_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.leaving_timestamp else ''
                    
                    # Format cost
                    cost = f"{reservation.parking_cost:.2f}" if reservation.parking_cost is not None else '0.00'
                    
                    writer.writerow({
                        'Reservation ID': reservation.id,
                        'Lot Name': lot_name,
                        'Spot Number': spot_number,
                        'Parking Timestamp': parking_time,
                        'Leaving Timestamp': leaving_time,
                        'Cost': cost,
                        'Status': reservation.status
                    })
                    
                except Exception as row_error:
                    print(f"Error processing reservation {reservation.id}: {str(row_error)}")
                    # Continue processing other reservations
                    continue
        
        print(f"CSV file generated successfully: {filename}")
        print(f"File saved at: {filepath}")
        
        # Notify user that export is ready (Requirement 8.5)
        subject = "Your Parking History Export is Ready"
        body = f"""Hello {user.username},

Your parking history export has been completed successfully!

File: {filename}
Total Reservations: {len(reservations)}

You can download your export file from the dashboard.

Best regards,
Vehicle Parking App Team"""
        
        send_email(user.email, subject, body)
        print(f"Notification sent to {user.email}")
        
        return filename
        
    except Exception as e:
        error_message = f"CSV export failed for user {user_id}: {str(e)}"
        print(error_message)
        
        # Attempt to notify user of failure
        try:
            user = User.query.get(user_id)
            if user:
                subject = "Parking History Export Failed"
                body = f"""Hello {user.username},

Unfortunately, your parking history export encountered an error and could not be completed.

Please try again later or contact support if the problem persists.

Error details: {str(e)}

Best regards,
Vehicle Parking App Team"""
                send_email(user.email, subject, body)
        except:
            pass  # Don't fail the task if notification fails
        
        raise  # Re-raise to mark task as failed in Celery

def send_email(to_email, subject, body, is_html=False):
    """
    Send email via SMTP or webhook.
    
    Supports multiple delivery methods:
    1. SMTP (if SMTP_SERVER is configured)
    2. Webhook (if WEBHOOK_URL is configured)
    3. Console output (fallback for development)
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        body: Email body content
        is_html: Whether body contains HTML (default: False)
    """
    try:
        # Check for SMTP configuration
        smtp_server = os.environ.get('SMTP_SERVER')
        smtp_port = os.environ.get('SMTP_PORT', 587)
        smtp_username = os.environ.get('SMTP_USERNAME')
        smtp_password = os.environ.get('SMTP_PASSWORD')
        smtp_from = os.environ.get('SMTP_FROM_EMAIL', smtp_username)
        
        if smtp_server and smtp_username and smtp_password:
            # Send via SMTP
            try:
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = smtp_from
                msg['To'] = to_email
                
                # Attach body
                mime_type = 'html' if is_html else 'plain'
                msg.attach(MIMEText(body, mime_type))
                
                # Connect and send
                with smtplib.SMTP(smtp_server, int(smtp_port)) as server:
                    server.starttls()
                    server.login(smtp_username, smtp_password)
                    server.send_message(msg)
                
                print(f"Email sent via SMTP to {to_email}")
                return True
                
            except Exception as smtp_error:
                print(f"SMTP error: {str(smtp_error)}")
                # Fall through to webhook or console
        
        # Check for webhook configuration
        webhook_url = os.environ.get('WEBHOOK_URL')
        if webhook_url:
            try:
                import requests
                payload = {
                    'to': to_email,
                    'subject': subject,
                    'body': body,
                    'is_html': is_html
                }
                response = requests.post(webhook_url, json=payload, timeout=10)
                response.raise_for_status()
                print(f"Email sent via webhook to {to_email}")
                return True
                
            except Exception as webhook_error:
                print(f"Webhook error: {str(webhook_error)}")
                # Fall through to console
        
        # Fallback: Console output for development/testing
        print(f"\n{'='*60}")
        print(f"EMAIL TO: {to_email}")
        print(f"SUBJECT: {subject}")
        print(f"{'='*60}")
        print(body)
        print(f"{'='*60}\n")
        return True
        
    except Exception as e:
        print(f"Error sending email to {to_email}: {str(e)}")
        return False
