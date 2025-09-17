"""
Configuration file with all hardcoded values for the MCP Workflow Service
Python port of config.js - No external configuration needed, everything is self-contained
"""

import os

class Config:
    """Configuration class with all hardcoded credentials and settings"""
    
    # Server Configuration
    PORT = 3200
    HOST = 'localhost'
    
    # Authentication Credentials (Hardcoded)
    AUTH = {
        'USERNAME': 'kavish.saxena@leegality.com',
        'PASSWORD': 'Test@126',
        'BASE_URL': 'https://preprod-gateway.leegality.com',
        'BASIC_AUTH': 'Basic bGVlZ2FsaXR5LWFwcDphZG1pbg==',  # leegality-app:admin base64
        'COOKIE': '_lee=Leegality',
        'BEARER_TOKEN': 'eyJ4NXQjUzI1NiI6ImxZYnVTSk9JR1E1MmhNUy1DeWJVb1A0RTExdFpnd3RjRWd1bHYwa0RuT0UiLCJraWQiOiJmZWM4MDNlNC00OWZlLTQ4ZmEtODc2YS0yNWMxZmFlNWUwMmYiLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJrYXZpc2guc2F4ZW5hQGxlZWdhbGl0eS5jb20iLCJhdWQiOiJpbnN0YW50LWxvZ2luLWFwcCIsIm5iZiI6MTc1ODA5MDQ1Miwic2NvcGUiOlsiKiJdLCJpc3MiOiJodHRwczovL3ByZXByb2QtZ2F0ZXdheS5sZWVnYWxpdHkuY29tL2F1dGgiLCJleHAiOjE3NTgwOTQwNTIsImlhdCI6MTc1ODA5MDQ1MiwianRpIjoiODJmNjI0NzItYzFiNC00NTFlLWIwZTEtMjU1MmE0MjY1NzRkIn0.fTLguAhbjUuvzx3MvAOZWumQlM5kEWQc0-3iIO1y3GBuwCsUxbLhGBuRo3xPzRCCVvMteMCmXSA5rqqvkH4J-okpMoyrqBrVXFoHLDKCfViPHIk3-DviO0f-SGBcuoIF9ugBb7uneMHvd9Ihtp6uuMDruu0UqTOZGibP2m50MLTqcnxwqkb1HcNjYI2Pb2Ao6kio05C-3GntR6IQOwHdmp9JoweMv9iYFA7bBHlrHhpB7xG7UmBLBOsbyRLQWqYM7sX5kx7sqBQ-QibW0xbZPWhOKl029LCeQgquQ3h1ilKiNBQ2KrT_Th59TnsVheB2qP8-q2cPWv7EtWrl_b3N2g'
    }
    
    # Workflow Template Configuration (Hardcoded)
    WORKFLOW_TEMPLATE = {
        'ID': 'f214c92a-8f67-489a-a4c6-2ef5ae0472c4',
        'VERSION': '0.1'
    }
    
    # Gemini AI Configuration (Hardcoded)
    GEMINI = {
        'API_KEY': 'AIzaSyDlwtCyXrlhQzMCAvK8QEEbh46D2AFf-xc',
        'MODEL': 'gemini-2.5-pro',
        'BASE_URL': 'https://generativelanguage.googleapis.com'
    }
    
    # API Endpoints
    ENDPOINTS = {
        'AUTH': '/auth/oauth2/token',
        'WORKFLOW_CREATE': '/workflow-manager/v1/workflow',
        'WORKFLOW_UPDATE': '/workflow-manager/v1/workflow',
        'WORKFLOW_APPROVE': '/workflow-manager/v1/workflow/approve',
        'WORKFLOW_GET': '/workflow-manager/v1/workflow'  # Added for verification
    }
    
    # Dynamic Properties Algorithm
    DYNAMIC_PROPERTIES = {
        'ALGO_PATH': '/Users/ronitsalvi/Desktop/Test 2/integration_with_services/dynamic_property_algo.sh'
    }
    
    # Default Workflow Settings
    DEFAULTS = {
        'WORKFLOW_NAME_PREFIX': 'NLP_Workflow_',
        'VERSION_DESCRIPTION': 'Created via NLP Python Interface',
        'TIMEOUT': 120000,  # 2 minutes in milliseconds
        'TIMEOUT_SECONDS': 180  # 3 minutes in seconds for Python requests
    }
    
    # UI Configuration
    UI = {
        'TITLE': 'MCP Workflow Builder - Natural Language Interface (Python)',
        'DESCRIPTION': 'Create and update workflows using natural language descriptions',
        'PROGRESS_STEPS': [
            '🔐 Authentication',
            '🆕 Workflow Setup', 
            '🤖 Gemini Processing',
            '📊 JSON Parsing',
            '🔧 Dynamic Properties',
            '🆔 UUID Generation',
            '🔄 Workflow Update',
            '🎉 Workflow Approval'
        ]
    }
    
    # HTTP Request Configuration
    HTTP = {
        'TIMEOUT': 180,  # seconds
        'RETRY_ATTEMPTS': 2,
        'RETRY_DELAY': 1,  # seconds
        'HEADERS': {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'MCP-Workflow-Builder-Python/1.0'
        }
    }
    
    # Logging Configuration
    LOGGING = {
        'LEVEL': 'INFO',
        'FORMAT': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        'DATE_FORMAT': '%Y-%m-%d %H:%M:%S'
    }
    
    @classmethod
    def get_auth_headers(cls):
        """Get authentication headers for API requests"""
        return {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'Authorization': cls.AUTH['BASIC_AUTH'],
            'Cookie': cls.AUTH['COOKIE']
        }
    
    @classmethod
    def get_api_headers(cls, bearer_token):
        """Get API headers with bearer token"""
        return {
            'Content-Type': 'application/json',
            'Accept': '*/*',
            'Authorization': f'Bearer {bearer_token}'
        }
    
    @classmethod
    def get_auth_payload(cls):
        """Get authentication payload"""
        return {
            'grant_type': 'password',
            'username': cls.AUTH['USERNAME'],
            'password': cls.AUTH['PASSWORD'],
            'scope': '',
            'refresh_token': ''
        }
    
    @classmethod
    def get_workflow_create_payload(cls, name):
        """Get workflow creation payload"""
        return {
            'name': name,
            'workflowTemplateId': cls.WORKFLOW_TEMPLATE['ID'],
            'workflowTemplateVersion': cls.WORKFLOW_TEMPLATE['VERSION'],
            'versionDescription': cls.DEFAULTS['VERSION_DESCRIPTION']
        }
    
    @classmethod
    def get_workflow_update_payload(cls, dynamic_properties, workflow_data=None):
        """Get workflow update payload with optional fallback"""
        return {
            'versionDescription': cls.DEFAULTS['VERSION_DESCRIPTION'],
            'dynamicProperties': dynamic_properties,
            'workflowData': workflow_data,  # Can be None for fallback
            'rules': []
        }
    
    @classmethod
    def get_workflow_approve_payload(cls, workflow_id, version):
        """Get workflow approval payload"""
        return {
            'workflowId': workflow_id,
            'version': version
        }
    
    @classmethod
    def generate_workflow_name(cls):
        """Generate unique workflow name"""
        import time
        timestamp = int(time.time() * 1000)
        return f"{cls.DEFAULTS['WORKFLOW_NAME_PREFIX']}{timestamp}"

# Create a global config instance for easy importing
CONFIG = Config()

# For backward compatibility with JavaScript-style imports
def get_config():
    """Get configuration instance"""
    return CONFIG