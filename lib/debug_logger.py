"""
Debug Logger for Request/Response Tracking
Saves all intermediate steps to files with specified prefixes
"""

import json
import os
import datetime
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class DebugLogger:
    """Logger for saving request/response data to files"""
    
    def __init__(self, base_dir: str = "example-delete-1_1", prefix: str = "6_3"):
        self.base_dir = base_dir
        self.prefix = prefix
        self.ensure_directory()
    
    def ensure_directory(self):
        """Ensure the logging directory exists"""
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)
    
    def log_data(self, step_name: str, data: Dict[str, Any], data_type: str = "request"):
        """
        Log data to a file
        
        Args:
            step_name: Name of the step (e.g., 'auth', 'gemini', 'workflow_create')
            data: Data to log
            data_type: Type of data ('request' or 'response')
        """
        try:
            filename = f"{self.prefix}_{step_name}_{data_type}.json"
            filepath = os.path.join(self.base_dir, filename)
            
            # Add timestamp to the data
            logged_data = {
                "timestamp": datetime.datetime.now().isoformat(),
                "step": step_name,
                "type": data_type,
                "data": data
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(logged_data, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"✅ Logged {step_name} {data_type} to {filename}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log {step_name} {data_type}: {str(e)}")
    
    def log_request(self, step_name: str, request_data: Dict[str, Any]):
        """Log request data"""
        self.log_data(step_name, request_data, "request")
    
    def log_response(self, step_name: str, response_data: Dict[str, Any]):
        """Log response data"""
        self.log_data(step_name, response_data, "response")
    
    def log_error(self, step_name: str, error_data: Dict[str, Any]):
        """Log error data"""
        self.log_data(step_name, error_data, "error")
    
    def log_step(self, step_name: str, request_data: Dict[str, Any], response_data: Dict[str, Any]):
        """Log both request and response for a step"""
        self.log_request(step_name, request_data)
        self.log_response(step_name, response_data)

# Global debug logger instance
debug_logger = DebugLogger()

def get_debug_logger() -> DebugLogger:
    """Get the global debug logger instance"""
    return debug_logger

def set_debug_prefix(prefix: str):
    """Set a new prefix for debug logging"""
    global debug_logger
    debug_logger.prefix = prefix

def set_debug_directory(directory: str):
    """Set a new directory for debug logging"""
    global debug_logger
    debug_logger.base_dir = directory
    debug_logger.ensure_directory()