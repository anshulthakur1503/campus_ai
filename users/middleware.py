"""
Custom middleware for Users app.
"""

import logging
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone

logger = logging.getLogger('campus_system')


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all HTTP requests for security and debugging.
    Records request method, path, user, and timestamps.
    """

    def process_request(self, request):
        """
        Log incoming request.
        
        Args:
            request: HTTP request object
            
        Returns:
            None
        """
        # Log request details
        method = request.method
        path = request.path
        user = request.user.email if request.user.is_authenticated else 'Anonymous'
        
        logger.info(f"Request: {method} {path} | User: {user}")
        
        # Store request start time for duration calculation
        request._start_time = timezone.now()

    def process_response(self, request, response):
        """
        Log response details including execution time.
        
        Args:
            request: HTTP request object
            response: HTTP response object
            
        Returns:
            response: Modified response object
        """
        # Calculate request duration
        if hasattr(request, '_start_time'):
            duration = (timezone.now() - request._start_time).total_seconds()
        else:
            duration = 0

        # Log response details
        method = request.method
        path = request.path
        status_code = response.status_code
        user = request.user.email if request.user.is_authenticated else 'Anonymous'

        # Log error responses
        if status_code >= 400:
            logger.warning(
                f"Response: {method} {path} | Status: {status_code} | "
                f"User: {user} | Duration: {duration:.2f}s"
            )
        else:
            logger.debug(
                f"Response: {method} {path} | Status: {status_code} | "
                f"User: {user} | Duration: {duration:.2f}s"
            )

        return response
