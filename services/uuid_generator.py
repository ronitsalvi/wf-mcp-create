"""
UUID Generator Service
Python port of uuid-generator.js - Generates UUIDs for all ID fields in workflow data
"""

import uuid
import logging
from typing import Dict, Any, List, Union
import copy

logger = logging.getLogger(__name__)

class UUIDGenerator:
    """
    UUID generator service for workflow data processing
    Replaces placeholder IDs with actual UUIDs in workflow structures
    """
    
    @staticmethod
    def process_workflow_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process workflow payload and generate UUIDs for all ID fields
        
        Args:
            payload: Dictionary containing dynamicProperties and workflowData
            
        Returns:
            Processed payload with UUIDs generated
        """
        try:
            logger.info('🆔 Processing workflow payload for UUID generation...')
            
            # Deep copy to avoid modifying original
            processed_payload = copy.deepcopy(payload)
            
            # Process workflow data
            if 'workflowData' in processed_payload and processed_payload['workflowData']:
                processed_payload['workflowData'] = UUIDGenerator._process_object(
                    processed_payload['workflowData']
                )
            
            # Dynamic properties typically don't need UUID generation for their structure
            # but we'll keep them as-is
            
            logger.info('✅ UUID generation completed')
            return processed_payload
            
        except Exception as e:
            logger.error(f'❌ UUID generation failed: {str(e)}')
            return payload  # Return original payload if processing fails
    
    @staticmethod
    def _process_object(obj: Union[Dict, List, Any]) -> Union[Dict, List, Any]:
        """
        Recursively process objects and arrays to generate UUIDs for ID fields
        
        Args:
            obj: Object to process (dict, list, or primitive)
            
        Returns:
            Processed object with UUIDs generated
        """
        if isinstance(obj, list):
            return [UUIDGenerator._process_object(item) for item in obj]
        
        if isinstance(obj, dict):
            processed = {}
            
            for key, value in obj.items():
                if key == 'id' and UUIDGenerator._should_replace_id(value):
                    # Generate UUID for ID fields that need replacement
                    processed[key] = str(uuid.uuid4())
                elif key == 'workflowContextId' and UUIDGenerator._should_replace_id(value):
                    # Special handling for workflowContextId
                    processed[key] = str(uuid.uuid4())
                elif isinstance(value, (dict, list)):
                    # Recursively process nested objects
                    processed[key] = UUIDGenerator._process_object(value)
                else:
                    # Keep other values as-is
                    processed[key] = value
            
            return processed
        
        return obj
    
    @staticmethod
    def _should_replace_id(value: Any) -> bool:
        """
        Determine if an ID value should be replaced with a UUID
        For generic approach, preserve meaningful placeholder IDs like document1, invitee1, signer1
        
        Args:
            value: The ID value to check
            
        Returns:
            True if the value should be replaced with a UUID
        """
        if value is None or value == '':
            return True
        
        if isinstance(value, str):
            # Preserve generic placeholders like document1, document2, invitee1, invitee2, signer1, signer2
            if any(value.startswith(prefix) for prefix in ['document', 'invitee', 'signer']):
                return False
            
            # Replace only generic placeholder values
            placeholder_values = {'uuid', 'id'}
            return value.lower() in placeholder_values
        
        if isinstance(value, int) and 1 <= value <= 10:
            # Replace small integer IDs (typically placeholders)
            return True
        
        return False
    
    @staticmethod
    def generate_uuid() -> str:
        """
        Generate a single UUID
        
        Returns:
            New UUID string
        """
        return str(uuid.uuid4())
    
    @staticmethod
    def generate_uuids(count: int) -> List[str]:
        """
        Generate multiple UUIDs
        
        Args:
            count: Number of UUIDs to generate
            
        Returns:
            List of UUID strings
        """
        return [str(uuid.uuid4()) for _ in range(count)]
    
    @staticmethod
    def is_valid_uuid(uuid_string: str) -> bool:
        """
        Validate UUID format
        
        Args:
            uuid_string: String to validate
            
        Returns:
            True if valid UUID format
        """
        try:
            uuid.UUID(uuid_string)
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def replace_specific_fields(data: Dict[str, Any], field_paths: List[str]) -> Dict[str, Any]:
        """
        Replace specific fields with UUIDs in workflow data
        
        Args:
            data: Data to process
            field_paths: List of field paths to replace (e.g., ['documents.0.id', 'invitees.inviteeCards.0.id'])
            
        Returns:
            Data with specified fields replaced with UUIDs
        """
        try:
            processed_data = copy.deepcopy(data)
            
            for path in field_paths:
                UUIDGenerator._set_nested_value(processed_data, path, str(uuid.uuid4()))
            
            return processed_data
        except Exception as e:
            logger.error(f'❌ Failed to replace specific fields: {str(e)}')
            return data
    
    @staticmethod
    def _set_nested_value(obj: Dict[str, Any], path: str, value: Any) -> None:
        """
        Set nested object value by path (e.g., 'documents.0.id')
        
        Args:
            obj: Object to modify
            path: Dot-separated path to the field
            value: Value to set
        """
        keys = path.split('.')
        current = obj
        
        for i, key in enumerate(keys[:-1]):
            if key.isdigit():
                key = int(key)
            
            if key not in current:
                # Create new dict or list based on next key
                next_key = keys[i + 1]
                current[key] = [] if next_key.isdigit() else {}
            
            current = current[key]
        
        final_key = keys[-1]
        if final_key.isdigit():
            final_key = int(final_key)
        
        current[final_key] = value
    
    @staticmethod
    def _get_nested_value(obj: Dict[str, Any], path: str) -> Any:
        """
        Get nested object value by path
        
        Args:
            obj: Object to read from
            path: Dot-separated path to the field
            
        Returns:
            Value at the specified path, or None if not found
        """
        current = obj
        for key in path.split('.'):
            if key.isdigit():
                key = int(key)
            
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and isinstance(key, int) and 0 <= key < len(current):
                current = current[key]
            else:
                return None
        
        return current