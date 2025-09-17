"""
Authentication Service
Python port of auth.js - Handles authentication with hardcoded credentials
"""

import requests
import logging
import time
from typing import Dict, Any, Optional
from urllib.parse import urlencode

from config import CONFIG
from lib.debug_logger import get_debug_logger

logger = logging.getLogger(__name__)

class AuthService:
    """
    Authentication service for Leegality API
    Handles OAuth2 password grant with hardcoded credentials
    """
    
    def __init__(self):
        self.base_url = CONFIG.AUTH['BASE_URL']
        self.session = requests.Session()
        self.session.headers.update(CONFIG.get_auth_headers())
        self.session.timeout = CONFIG.DEFAULTS['TIMEOUT_SECONDS'] / 2  # 60 seconds for auth
        
        # Token caching
        self._cached_token = None
        self._token_expires_at = 0
    
    def authenticate(self, external_token: Optional[str] = None) -> Dict[str, Any]:
        """
        Authenticate using external bearer token or fallback to hardcoded token
        Returns authentication result with token
        
        Args:
            external_token: Bearer token provided externally (e.g., from CLI)
        """
        debug_logger = get_debug_logger()
        
        try:
            # Log authentication request
            auth_request = {
                "external_token_provided": bool(external_token),
                "external_token_preview": external_token[:20] + "..." if external_token else None,
                "fallback_token_preview": CONFIG.AUTH['BEARER_TOKEN'][:20] + "..." if CONFIG.AUTH['BEARER_TOKEN'] else None,
                "method": "bearer_token_authentication"
            }
            debug_logger.log_request("auth", auth_request)
            
            # Use external token if provided
            if external_token:
                logger.info('🔐 Using external bearer token...')
                bearer_token = external_token
                source = 'external_bearer_token'
            else:
                logger.info('🔐 Using hardcoded bearer token...')
                bearer_token = CONFIG.AUTH['BEARER_TOKEN']
                source = 'hardcoded_bearer_token'
            
            if not bearer_token:
                logger.error('❌ No bearer token available')
                error_response = {
                    'success': False,
                    'error': 'No bearer token provided or configured'
                }
                debug_logger.log_response("auth", error_response)
                return error_response
            
            logger.info('✅ Authentication successful (using bearer token)')
            
            # Cache the token (treat as long-lived)
            self._cached_token = bearer_token
            self._token_expires_at = time.time() + 86400  # Cache for 24 hours
            
            auth_response = {
                'success': True,
                'token': bearer_token,
                'expires_in': 86400,  # 24 hours
                'token_type': 'Bearer',
                'scope': '*',
                'cached': False,
                'source': source
            }
            
            # Log response with token preview for security
            debug_response = auth_response.copy()
            debug_response['token'] = bearer_token[:20] + "..." if bearer_token else None
            debug_logger.log_response("auth", debug_response)
            
            return auth_response
                
        except Exception as e:
            logger.error(f'❌ Authentication failed: {str(e)}')
            error_response = {
                'success': False,
                'error': str(e)
            }
            debug_logger.log_error("auth", error_response)
            return error_response
    
    def _handle_auth_error(self, error: requests.exceptions.RequestException) -> Dict[str, Any]:
        """Handle authentication errors with specific error messages"""
        error_message = 'Authentication failed'
        
        if hasattr(error, 'response') and error.response is not None:
            try:
                error_data = error.response.json()
                error_type = error_data.get('error', '')
                
                if error_type == 'invalid_grant':
                    error_message = 'Invalid username or password'
                elif error_type == 'invalid_client':
                    error_message = 'Client authentication failed'
                elif error_type:
                    error_message = f'Authentication failed: {error_type}'
                else:
                    error_message = f'Authentication failed: HTTP {error.response.status_code}'
                    
            except (ValueError, KeyError):
                error_message = f'Authentication failed: HTTP {error.response.status_code}'
        elif hasattr(error, 'message'):
            error_message = str(error)
        
        return {
            'success': False,
            'error': error_message
        }
    
    def _is_cached_token_valid(self) -> bool:
        """Check if cached token is still valid"""
        return (
            self._cached_token is not None and 
            time.time() < self._token_expires_at
        )
    
    def is_token_valid(self, token: str, expires_in: int, issued_at: Optional[float] = None) -> bool:
        """
        Validate if a token is still valid (basic check)
        
        Args:
            token: The access token
            expires_in: Token expiry time in seconds
            issued_at: When token was issued (timestamp), defaults to current time
        
        Returns:
            True if token is likely still valid
        """
        if not token or not expires_in:
            return False
        
        if issued_at is None:
            issued_at = time.time()
        
        expiry_time = issued_at + expires_in
        current_time = time.time()
        
        # Add 60 second buffer for network delays
        return current_time < (expiry_time - 60)
    
    def clear_cached_token(self):
        """Clear cached authentication token"""
        self._cached_token = None
        self._token_expires_at = 0
        logger.info('🗑️ Cleared cached authentication token')
    
    def get_cached_token(self) -> Optional[str]:
        """Get cached token if valid, otherwise None"""
        if self._is_cached_token_valid():
            return self._cached_token
        return None