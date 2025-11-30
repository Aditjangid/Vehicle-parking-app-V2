"""
Validation utilities for API request data.
Provides comprehensive validation functions for parking lot, reservation, and user data.
"""
import re
from typing import Dict, Tuple, Optional


def validate_email(email: str) -> bool:
    """Validate email format using regex."""
    if not email or not isinstance(email, str):
        return False
    # Basic email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password_strength(password: str) -> Tuple[bool, Optional[str]]:
    """
    Validate password strength.
    Requirements: At least 6 characters
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password or not isinstance(password, str):
        return False, "Password is required"
    
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    return True, None


def validate_user_registration_data(data: Dict) -> Tuple[bool, Optional[Dict]]:
    """
    Validate user registration data.
    
    Args:
        data: Dictionary containing registration data
        
    Returns:
        Tuple of (is_valid, error_response_dict)
    """
    if not data:
        return False, {
            'message': 'Request body is required',
            'error_code': 'MISSING_REQUEST_BODY',
            'details': {}
        }
    
    # Check required fields
    required_fields = ['username', 'email', 'password']
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return False, {
            'message': f'Missing required fields: {", ".join(missing_fields)}',
            'error_code': 'MISSING_REQUIRED_FIELDS',
            'details': {
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }
        }
    
    # Validate username
    username = data.get('username')
    if not isinstance(username, str):
        return False, {
            'message': 'Username must be a string',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'username',
                'expected_type': 'string',
                'received_type': type(username).__name__
            }
        }
    
    if len(username.strip()) < 3:
        return False, {
            'message': 'Username must be at least 3 characters long',
            'error_code': 'INVALID_USERNAME',
            'details': {
                'field': 'username',
                'reason': 'Must be at least 3 characters',
                'current_length': len(username.strip())
            }
        }
    
    # Validate email format
    email = data.get('email')
    if not isinstance(email, str):
        return False, {
            'message': 'Email must be a string',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'email',
                'expected_type': 'string',
                'received_type': type(email).__name__
            }
        }
    
    if not validate_email(email):
        return False, {
            'message': 'Invalid email format',
            'error_code': 'INVALID_EMAIL_FORMAT',
            'details': {
                'field': 'email',
                'reason': 'Email must be in valid format (e.g., user@example.com)'
            }
        }
    
    # Validate password strength
    password = data.get('password')
    if not isinstance(password, str):
        return False, {
            'message': 'Password must be a string',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'password',
                'expected_type': 'string',
                'received_type': type(password).__name__
            }
        }
    
    is_valid, error_msg = validate_password_strength(password)
    if not is_valid:
        return False, {
            'message': error_msg,
            'error_code': 'WEAK_PASSWORD',
            'details': {
                'field': 'password',
                'reason': error_msg
            }
        }
    
    return True, None


def validate_user_login_data(data: Dict) -> Tuple[bool, Optional[Dict]]:
    """
    Validate user login data.
    
    Args:
        data: Dictionary containing login data
        
    Returns:
        Tuple of (is_valid, error_response_dict)
    """
    if not data:
        return False, {
            'message': 'Request body is required',
            'error_code': 'MISSING_REQUEST_BODY',
            'details': {}
        }
    
    # Check required fields
    required_fields = ['username', 'password']
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return False, {
            'message': f'Missing required fields: {", ".join(missing_fields)}',
            'error_code': 'MISSING_REQUIRED_FIELDS',
            'details': {
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }
        }
    
    # Validate data types
    username = data.get('username')
    if not isinstance(username, str):
        return False, {
            'message': 'Username must be a string',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'username',
                'expected_type': 'string',
                'received_type': type(username).__name__
            }
        }
    
    password = data.get('password')
    if not isinstance(password, str):
        return False, {
            'message': 'Password must be a string',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'password',
                'expected_type': 'string',
                'received_type': type(password).__name__
            }
        }
    
    return True, None


def validate_parking_lot_data(data: Dict, is_update: bool = False) -> Tuple[bool, Optional[Dict]]:
    """
    Validate parking lot creation or update data.
    
    Args:
        data: Dictionary containing parking lot data
        is_update: If True, required fields are optional (partial update)
        
    Returns:
        Tuple of (is_valid, error_response_dict)
    """
    if not data:
        return False, {
            'message': 'Request body is required',
            'error_code': 'MISSING_REQUEST_BODY',
            'details': {}
        }
    
    # Check required fields for creation
    if not is_update:
        required_fields = ['name', 'address', 'pin_code', 'price_per_hour', 'number_of_spots']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return False, {
                'message': f'Missing required fields: {", ".join(missing_fields)}',
                'error_code': 'MISSING_REQUIRED_FIELDS',
                'details': {
                    'missing_fields': missing_fields,
                    'required_fields': required_fields
                }
            }
    
    # Validate name
    if 'name' in data:
        name = data['name']
        if not isinstance(name, str):
            return False, {
                'message': 'Name must be a string',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'name',
                    'expected_type': 'string',
                    'received_type': type(name).__name__
                }
            }
        
        if len(name.strip()) == 0:
            return False, {
                'message': 'Name cannot be empty',
                'error_code': 'INVALID_VALUE',
                'details': {
                    'field': 'name',
                    'reason': 'Name must contain at least one non-whitespace character'
                }
            }
    
    # Validate address
    if 'address' in data:
        address = data['address']
        if not isinstance(address, str):
            return False, {
                'message': 'Address must be a string',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'address',
                    'expected_type': 'string',
                    'received_type': type(address).__name__
                }
            }
        
        if len(address.strip()) == 0:
            return False, {
                'message': 'Address cannot be empty',
                'error_code': 'INVALID_VALUE',
                'details': {
                    'field': 'address',
                    'reason': 'Address must contain at least one non-whitespace character'
                }
            }
    
    # Validate pin_code
    if 'pin_code' in data:
        pin_code = data['pin_code']
        if not isinstance(pin_code, str):
            return False, {
                'message': 'Pin code must be a string',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'pin_code',
                    'expected_type': 'string',
                    'received_type': type(pin_code).__name__
                }
            }
        
        # Validate pin code format (alphanumeric, 3-10 characters)
        if not re.match(r'^[a-zA-Z0-9]{3,10}$', pin_code):
            return False, {
                'message': 'Invalid pin code format',
                'error_code': 'INVALID_PIN_CODE',
                'details': {
                    'field': 'pin_code',
                    'reason': 'Pin code must be 3-10 alphanumeric characters',
                    'value': pin_code
                }
            }
    
    # Validate price_per_hour
    if 'price_per_hour' in data:
        price = data['price_per_hour']
        
        # Try to convert to float
        try:
            price_float = float(price)
        except (ValueError, TypeError):
            return False, {
                'message': 'Price per hour must be a number',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'price_per_hour',
                    'expected_type': 'number',
                    'received_type': type(price).__name__
                }
            }
        
        if price_float <= 0:
            return False, {
                'message': 'Price per hour must be greater than 0',
                'error_code': 'INVALID_VALUE',
                'details': {
                    'field': 'price_per_hour',
                    'reason': 'Price must be a positive number',
                    'value': price_float
                }
            }
    
    # Validate number_of_spots
    if 'number_of_spots' in data:
        spots = data['number_of_spots']
        
        # Try to convert to int
        try:
            spots_int = int(spots)
        except (ValueError, TypeError):
            return False, {
                'message': 'Number of spots must be an integer',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'number_of_spots',
                    'expected_type': 'integer',
                    'received_type': type(spots).__name__
                }
            }
        
        if spots_int <= 0:
            return False, {
                'message': 'Number of spots must be greater than 0',
                'error_code': 'INVALID_VALUE',
                'details': {
                    'field': 'number_of_spots',
                    'reason': 'Must be a positive integer',
                    'value': spots_int
                }
            }
    
    # Validate prime_location_name if provided (optional field)
    if 'prime_location_name' in data and data['prime_location_name'] is not None:
        prime_location = data['prime_location_name']
        if not isinstance(prime_location, str):
            return False, {
                'message': 'Prime location name must be a string',
                'error_code': 'INVALID_DATA_TYPE',
                'details': {
                    'field': 'prime_location_name',
                    'expected_type': 'string',
                    'received_type': type(prime_location).__name__
                }
            }
    
    return True, None


def validate_reservation_data(data: Dict) -> Tuple[bool, Optional[Dict]]:
    """
    Validate reservation creation data.
    
    Args:
        data: Dictionary containing reservation data
        
    Returns:
        Tuple of (is_valid, error_response_dict)
    """
    if not data:
        return False, {
            'message': 'Request body is required',
            'error_code': 'MISSING_REQUEST_BODY',
            'details': {}
        }
    
    # Check required fields
    if 'lot_id' not in data:
        return False, {
            'message': 'Missing required field: lot_id',
            'error_code': 'MISSING_REQUIRED_FIELDS',
            'details': {
                'missing_fields': ['lot_id'],
                'required_fields': ['lot_id']
            }
        }
    
    # Validate lot_id
    lot_id = data['lot_id']
    
    # Try to convert to int
    try:
        lot_id_int = int(lot_id)
    except (ValueError, TypeError):
        return False, {
            'message': 'Lot ID must be an integer',
            'error_code': 'INVALID_DATA_TYPE',
            'details': {
                'field': 'lot_id',
                'expected_type': 'integer',
                'received_type': type(lot_id).__name__
            }
        }
    
    if lot_id_int <= 0:
        return False, {
            'message': 'Lot ID must be greater than 0',
            'error_code': 'INVALID_VALUE',
            'details': {
                'field': 'lot_id',
                'reason': 'Must be a positive integer',
                'value': lot_id_int
            }
        }
    
    return True, None
