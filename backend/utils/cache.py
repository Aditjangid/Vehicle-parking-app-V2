import redis
from config import Config
from functools import wraps
from flask import request, jsonify
import json
import hashlib

# Create Redis client with timeout
try:
    redis_client = redis.from_url(Config.REDIS_URL, socket_connect_timeout=0.5, socket_timeout=0.5)
    # Test connection
    redis_client.ping()
    REDIS_AVAILABLE = True
except:
    REDIS_AVAILABLE = False
    redis_client = None

def get_cache_key(prefix=None, include_args=True, include_query=True):
    """
    Generate a cache key based on request path, args, and query parameters.
    
    Args:
        prefix: Optional prefix for the cache key (e.g., 'parking_lots', 'stats')
        include_args: Whether to include URL path arguments in the key
        include_query: Whether to include query parameters in the key
    
    Returns:
        A unique cache key string
    """
    key_parts = []
    
    if prefix:
        key_parts.append(f"cache:{prefix}")
    else:
        key_parts.append("cache")
    
    # Add the request path
    key_parts.append(request.path)
    
    # Add query parameters if requested
    if include_query and request.args:
        query_string = "&".join(f"{k}={v}" for k, v in sorted(request.args.items()))
        query_hash = hashlib.md5(query_string.encode()).hexdigest()[:8]
        key_parts.append(query_hash)
    
    return ":".join(key_parts)

def cache_response(timeout=300, key_prefix=None):
    """
    Decorator to cache API responses in Redis.
    
    Args:
        timeout: Cache TTL in seconds (default: 300 = 5 minutes)
        key_prefix: Optional prefix for cache key organization
    
    Usage:
        @cache_response(timeout=60, key_prefix='parking_lots')
        def get_parking_lots():
            ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Skip caching if Redis is not available
            if not REDIS_AVAILABLE or not redis_client:
                return f(*args, **kwargs)
                
            # Only cache GET requests
            if request.method != 'GET':
                return f(*args, **kwargs)
            
            # Generate cache key
            cache_key = get_cache_key(prefix=key_prefix)
            
            # Check if data is in cache
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    return jsonify(json.loads(cached_data)), 200
            except Exception as e:
                # If Redis fails, continue without cache
                print(f"Cache read error: {e}")
            
            # Execute the function
            response = f(*args, **kwargs)
            
            # If response is successful, cache it
            if isinstance(response, tuple) and len(response) >= 2:
                status_code = response[1]
                if status_code == 200:
                    try:
                        data = response[0].get_json()
                        redis_client.setex(cache_key, timeout, json.dumps(data))
                    except Exception as e:
                        print(f"Cache write error: {e}")
            
            return response
        return decorated_function
    return decorator

def invalidate_cache(pattern):
    """
    Invalidate cache entries matching a pattern.
    
    Args:
        pattern: Redis key pattern (e.g., 'cache:parking_lots:*')
    
    Usage:
        invalidate_cache('cache:parking_lots:*')
    """
    # Skip if Redis is not available
    if not REDIS_AVAILABLE or not redis_client:
        return
        
    try:
        keys_to_delete = []
        # Use scan_iter with a small count to avoid blocking
        for key in redis_client.scan_iter(match=pattern, count=10):
            keys_to_delete.append(key)
            # Limit to prevent excessive memory usage
            if len(keys_to_delete) >= 100:
                break
        
        if keys_to_delete:
            redis_client.delete(*keys_to_delete)
            print(f"Invalidated {len(keys_to_delete)} cache entries matching '{pattern}'")
    except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
        # Redis not available or timeout, silently skip cache invalidation
        pass
    except Exception as e:
        # Log other errors but don't fail the request
        print(f"Cache invalidation error: {e}")

def invalidate_parking_lots_cache():
    """Invalidate all parking lots related cache entries."""
    invalidate_cache('cache:parking_lots:*')
    invalidate_cache('cache:available_spots:*')

def invalidate_stats_cache():
    """Invalidate all statistics cache entries."""
    invalidate_cache('cache:admin:stats:*')
    invalidate_cache('cache:user:*:stats:*')

def invalidate_available_spots_cache(lot_id=None):
    """
    Invalidate available spots cache.
    
    Args:
        lot_id: Optional specific lot ID to invalidate, or None for all lots
    """
    if lot_id:
        invalidate_cache(f'cache:available_spots:{lot_id}:*')
    else:
        invalidate_cache('cache:available_spots:*')

def clear_cache(pattern):
    """Legacy function - use invalidate_cache instead."""
    invalidate_cache(pattern)
