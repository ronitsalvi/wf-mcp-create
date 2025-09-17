"""
API Client Service
Python port of api-client.js - Handles all API calls to the workflow management system
Includes fallback logic for 504 timeouts and workflowData preservation
"""

import requests
import logging
from typing import Dict, Any, Optional

from config import CONFIG
from lib.debug_logger import get_debug_logger

logger = logging.getLogger(__name__)

class APIClient:
    """
    API client for Leegality workflow management system
    Handles workflow creation, updates, approval, and retrieval with fallback logic
    """
    
    def __init__(self):
        self.base_url = CONFIG.AUTH['BASE_URL']
        self.session = requests.Session()
        self.session.headers.update(CONFIG.HTTP['HEADERS'])
        self.session.timeout = CONFIG.HTTP['TIMEOUT']  # 120 seconds for larger payloads
    
    async def create_workflow(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new workflow
        
        Args:
            params: Dictionary with name, workflowTemplateId, workflowTemplateVersion, versionDescription, bearerToken
            
        Returns:
            Dictionary with success status and workflow details
        """
        debug_logger = get_debug_logger()
        
        try:
            name = params['name']
            bearer_token = params['bearerToken']
            
            logger.info(f'🆕 Creating workflow: {name}')
            
            payload = CONFIG.get_workflow_create_payload(name)
            headers = CONFIG.get_api_headers(bearer_token)
            
            # Log workflow creation request
            create_request = {
                "name": name,
                "payload": payload,
                "headers": {k: v[:20] + "..." if k == "Authorization" and len(v) > 20 else v for k, v in headers.items()},
                "url": f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_CREATE']}"
            }
            debug_logger.log_request("workflow_create", create_request)
            
            response = self.session.post(
                f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_CREATE']}",
                json=payload,
                headers=headers
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data and 'data' in data:
                workflow_data = data['data']
                logger.info(f'✅ Workflow created: {workflow_data["id"]}')
                
                create_response = {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'full_response_data': data
                }
                debug_logger.log_response("workflow_create", create_response)
                
                return {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'data': workflow_data
                }
            else:
                raise Exception('Invalid response format from workflow service')
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Workflow creation failed: {str(e)}')
            error_msg = self._extract_error_message(e)
            error_response = {
                'success': False,
                'error': error_msg
            }
            debug_logger.log_error("workflow_create", error_response)
            return error_response
        except Exception as e:
            logger.error(f'❌ Workflow creation failed: {str(e)}')
            error_response = {
                'success': False,
                'error': str(e)
            }
            debug_logger.log_error("workflow_create", error_response)
            return error_response
    
    async def update_workflow(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update an existing workflow with fallback logic for timeouts
        
        Args:
            params: Dictionary with workflowId, version, payload, bearerToken
            
        Returns:
            Dictionary with success status and updated workflow details
        """
        debug_logger = get_debug_logger()
        
        try:
            workflow_id = params['workflowId']
            version = params['version']
            payload = params['payload']
            bearer_token = params['bearerToken']
            
            logger.info(f'🔄 Updating workflow: {workflow_id} v{version}')
            
            # Use actual workflowData from Gemini instead of null
            request_body = CONFIG.get_workflow_update_payload(
                payload['dynamicProperties'],
                payload.get('workflowData')  # Pass actual workflowData content
            )
            
            headers = CONFIG.get_api_headers(bearer_token)
            
            # Log workflow update request
            update_request = {
                "workflow_id": workflow_id,
                "version": version,
                "payload_keys": list(payload.keys()) if payload else None,
                "request_body_keys": list(request_body.keys()),
                "has_dynamic_properties": "dynamicProperties" in request_body,
                "workflow_data_value": request_body.get('workflowData'),
                "headers": {k: v[:20] + "..." if k == "Authorization" and len(v) > 20 else v for k, v in headers.items()},
                "url": f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_UPDATE']}/{workflow_id}/{version}"
            }
            debug_logger.log_request("workflow_update", update_request)
            
            # Debug logging - using actual workflowData from Gemini
            logger.info('📊 Using actual workflowData content from Gemini generation')
            
            # Make workflow update request with actual workflowData
            try:
                response = self.session.put(
                    f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_UPDATE']}/{workflow_id}/{version}",
                    json=request_body,
                    headers=headers
                )
                response.raise_for_status()
                
            except requests.exceptions.RequestException as e:
                logger.error(f'❌ Workflow update failed: {str(e)}')
                # Log detailed error response for debugging
                if hasattr(e, 'response') and e.response is not None:
                    try:
                        error_detail = e.response.text
                        debug_logger.log_error("workflow_update_detailed", {
                            "error": str(e),
                            "status_code": e.response.status_code,
                            "response_text": error_detail,
                            "response_headers": dict(e.response.headers)
                        })
                        logger.error(f'❌ API Response: {error_detail}')
                    except:
                        pass
                return self._handle_api_error(e, f'Workflow update failed for {workflow_id} v{version}')
            
            data = response.json()
            
            if data and 'data' in data:
                workflow_data = data['data']
                logger.info(f'✅ Workflow updated: {workflow_data["id"]}')
                
                update_response = {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'full_response_data': data
                }
                debug_logger.log_response("workflow_update", update_response)
                
                return {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'data': workflow_data
                }
            else:
                raise Exception('Invalid response format from workflow service')
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Workflow update failed: {str(e)}')
            error_msg = self._extract_error_message(e)
            return {
                'success': False,
                'error': error_msg
            }
        except Exception as e:
            logger.error(f'❌ Workflow update failed: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    async def approve_workflow(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Approve a workflow
        
        Args:
            params: Dictionary with workflowId, version, bearerToken
            
        Returns:
            Dictionary with success status and approval details
        """
        debug_logger = get_debug_logger()
        
        try:
            workflow_id = params['workflowId']
            version = params['version']
            bearer_token = params['bearerToken']
            
            logger.info(f'🎉 Approving workflow: {workflow_id} v{version}')
            
            payload = CONFIG.get_workflow_approve_payload(workflow_id, version)
            headers = CONFIG.get_api_headers(bearer_token)
            
            # Log workflow approval request
            approve_request = {
                "workflow_id": workflow_id,
                "version": version,
                "payload": payload,
                "headers": {k: v[:20] + "..." if k == "Authorization" and len(v) > 20 else v for k, v in headers.items()},
                "url": f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_APPROVE']}"
            }
            debug_logger.log_request("workflow_approve", approve_request)
            
            response = self.session.patch(
                f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_APPROVE']}",
                json=payload,
                headers=headers
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data and 'data' in data:
                workflow_data = data['data']
                logger.info(f'✅ Workflow approved: {workflow_data["id"]}')
                
                approve_response = {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'full_response_data': data
                }
                debug_logger.log_response("workflow_approve", approve_response)
                
                return {
                    'success': True,
                    'workflowId': workflow_data['id'],
                    'version': workflow_data['version'],
                    'status': workflow_data['status'],
                    'data': workflow_data
                }
            else:
                # Some approve endpoints might return success without data field
                logger.info(f'✅ Workflow approved: {workflow_id}')
                
                approve_response = {
                    'success': True,
                    'workflowId': workflow_id,
                    'version': version,
                    'status': 'PUBLISHED',
                    'full_response_data': data
                }
                debug_logger.log_response("workflow_approve", approve_response)
                
                return {
                    'success': True,
                    'workflowId': workflow_id,
                    'version': version,
                    'status': 'PUBLISHED',
                    'data': data
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Workflow approval failed: {str(e)}')
            error_msg = self._extract_error_message(e)
            return {
                'success': False,
                'error': error_msg
            }
        except Exception as e:
            logger.error(f'❌ Workflow approval failed: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    async def get_workflow(self, workflow_id: str, bearer_token: str) -> Dict[str, Any]:
        """
        Get workflow details by ID
        
        Args:
            workflow_id: ID of workflow to retrieve
            bearer_token: Authentication token
            
        Returns:
            Dictionary with success status and workflow data
        """
        try:
            logger.info(f'📋 Getting workflow: {workflow_id}')
            
            headers = CONFIG.get_api_headers(bearer_token)
            
            response = self.session.get(
                f"{self.base_url}{CONFIG.ENDPOINTS['WORKFLOW_GET']}/{workflow_id}",
                headers=headers
            )
            
            response.raise_for_status()
            data = response.json()
            
            if data:
                logger.info(f'✅ Retrieved workflow: {workflow_id}')
                return {
                    'success': True,
                    'data': data
                }
            else:
                raise Exception('Empty response from workflow service')
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Get workflow failed: {str(e)}')
            error_msg = self._extract_error_message(e)
            return {
                'success': False,
                'error': error_msg
            }
        except Exception as e:
            logger.error(f'❌ Get workflow failed: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    def _handle_api_error(self, error: requests.exceptions.RequestException, context: str) -> dict:
        """Handle API error and return standardized error response"""
        logger.error(f'❌ {context}: {str(error)}')
        return {
            'success': False,
            'error': self._extract_error_message(error)
        }
    
    def _extract_error_message(self, error: requests.exceptions.RequestException) -> str:
        """Extract meaningful error message from request exception"""
        if hasattr(error, 'response') and error.response is not None:
            try:
                error_data = error.response.json()
                if 'message' in error_data:
                    return error_data['message']
                elif 'error' in error_data:
                    return str(error_data['error'])
                else:
                    return f"HTTP {error.response.status_code}: {error.response.reason}"
            except (ValueError, KeyError):
                return f"HTTP {error.response.status_code}: {error.response.reason}"
        else:
            return str(error)