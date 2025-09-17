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
        Now includes comprehensive reference resolution for documentReference patterns
        
        Args:
            payload: Dictionary containing dynamicProperties and workflowData
            
        Returns:
            Processed payload with UUIDs generated and references resolved
        """
        try:
            logger.info('🆔 Processing workflow payload for UUID generation...')
            
            # Deep copy to avoid modifying original
            processed_payload = copy.deepcopy(payload)
            
            # Initialize ID mapping for tracking changes
            id_mapping = {}
            
            # Process workflow data with mapping collection
            if 'workflowData' in processed_payload and processed_payload['workflowData']:
                processed_payload['workflowData'] = UUIDGenerator._process_object_with_mapping(
                    processed_payload['workflowData'], id_mapping
                )
            
            # Phase 2: Update all document references using the mapping
            if id_mapping:
                logger.info(f'🔗 Updating document references with {len(id_mapping)} ID mappings...')
                processed_payload['workflowData'] = UUIDGenerator._update_document_references(
                    processed_payload['workflowData'], id_mapping
                )
            
            # Dynamic properties typically don't need UUID generation for their structure
            # but we'll keep them as-is
            
            logger.info('✅ UUID generation and reference resolution completed')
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
    def _process_object_with_mapping(obj: Union[Dict, List, Any], id_mapping: Dict[str, str]) -> Union[Dict, List, Any]:
        """
        Recursively process objects and arrays to generate UUIDs for ID fields
        Collects mapping of old IDs to new UUIDs for reference resolution
        
        Args:
            obj: Object to process (dict, list, or primitive)
            id_mapping: Dictionary to collect old_id -> new_uuid mappings
            
        Returns:
            Processed object with UUIDs generated
        """
        if isinstance(obj, list):
            return [UUIDGenerator._process_object_with_mapping(item, id_mapping) for item in obj]
        
        if isinstance(obj, dict):
            processed = {}
            
            for key, value in obj.items():
                if key == 'id' and UUIDGenerator._should_replace_id(value):
                    # Generate UUID for ID fields that need replacement
                    new_uuid = str(uuid.uuid4())
                    processed[key] = new_uuid
                    
                    # Collect mapping for reference resolution
                    if isinstance(value, str) and value:
                        id_mapping[value] = new_uuid
                        logger.debug(f'🔗 ID mapping: {value} -> {new_uuid}')
                        
                elif key == 'workflowContextId' and UUIDGenerator._should_replace_id(value):
                    # Special handling for workflowContextId
                    new_uuid = str(uuid.uuid4())
                    processed[key] = new_uuid
                    
                    # Collect mapping for reference resolution
                    if isinstance(value, str) and value:
                        id_mapping[value] = new_uuid
                        
                elif isinstance(value, (dict, list)):
                    # Recursively process nested objects
                    processed[key] = UUIDGenerator._process_object_with_mapping(value, id_mapping)
                else:
                    # Keep other values as-is
                    processed[key] = value
            
            return processed
        
        return obj
    
    @staticmethod
    def _should_replace_id(value: Any) -> bool:
        """
        Determine if an ID value should be replaced with a UUID
        Now replaces ALL placeholder IDs to enable proper reference resolution
        
        Args:
            value: The ID value to check
            
        Returns:
            True if the value should be replaced with a UUID
        """
        if value is None or value == '':
            return True
        
        if isinstance(value, str):
            # Replace ALL placeholder IDs including document1, invitee1, signer1, etc.
            # This enables proper reference resolution in documentReference fields
            placeholder_prefixes = ['document', 'invitee', 'signer', 'detail', 'combination', 'uuid', 'id']
            if any(value.startswith(prefix) for prefix in placeholder_prefixes):
                return True
            
            # Replace generic placeholder values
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
    def _update_document_references(obj: Union[Dict, List, Any], id_mapping: Dict[str, str]) -> Union[Dict, List, Any]:
        """
        Update all document reference patterns in the workflow data
        Handles multiple reference types: documentReference, documentId, documentPath, etc.
        
        Args:
            obj: Object to process (dict, list, or primitive)
            id_mapping: Dictionary mapping old_id -> new_uuid
            
        Returns:
            Object with all document references updated to use UUIDs
        """
        if isinstance(obj, list):
            return [UUIDGenerator._update_document_references(item, id_mapping) for item in obj]
        
        if isinstance(obj, dict):
            processed = {}
            
            for key, value in obj.items():
                if isinstance(value, str):
                    # Update string values that contain document references
                    updated_value = UUIDGenerator._resolve_reference_patterns(value, id_mapping)
                    processed[key] = updated_value
                elif isinstance(value, (dict, list)):
                    # Recursively process nested objects
                    processed[key] = UUIDGenerator._update_document_references(value, id_mapping)
                else:
                    # Keep other values as-is
                    processed[key] = value
            
            return processed
        
        return obj
    
    @staticmethod
    def _resolve_reference_patterns(value: str, id_mapping: Dict[str, str]) -> str:
        """
        Resolve document reference patterns in string values
        Handles patterns like:
        - /documents/document1 -> /documents/{uuid}
        - document1 -> {uuid} (for direct ID references)
        
        Args:
            value: String value to process
            id_mapping: Dictionary mapping old_id -> new_uuid
            
        Returns:
            String with resolved references
        """
        import re
        
        updated_value = value
        
        # Pattern 1: /documents/{old_id} -> /documents/{new_uuid}
        for old_id, new_uuid in id_mapping.items():
            # Handle /documents/document1 pattern
            pattern = f"/documents/{old_id}"
            if pattern in updated_value:
                replacement = f"/documents/{new_uuid}"
                updated_value = updated_value.replace(pattern, replacement)
                logger.debug(f'🔗 Updated reference: {pattern} -> {replacement}')
        
        # Pattern 2: Direct ID references (document1 -> uuid)
        for old_id, new_uuid in id_mapping.items():
            # Only replace if it's an exact match to avoid partial replacements
            if updated_value == old_id:
                updated_value = new_uuid
                logger.debug(f'🔗 Updated direct reference: {old_id} -> {new_uuid}')
                break
        
        # Pattern 3: Path references containing document IDs
        # Handle patterns like /documents/document1/subDocuments/...
        for old_id, new_uuid in id_mapping.items():
            pattern = f"/documents/{old_id}/"
            if pattern in updated_value:
                replacement = f"/documents/{new_uuid}/"
                updated_value = updated_value.replace(pattern, replacement)
                logger.debug(f'🔗 Updated path reference: {pattern} -> {replacement}')
        
        return updated_value
    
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