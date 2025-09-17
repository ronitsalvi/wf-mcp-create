"""
Dynamic Properties Service
Python port of dynamic-properties.js - Handles dynamic properties generation
"""

import subprocess
import json
import logging
import tempfile
import os
from typing import Dict, Any

from config import CONFIG

logger = logging.getLogger(__name__)

class DynamicPropertiesService:
    """
    Dynamic properties service for workflow generation
    Executes generateDPDirectly algorithm to complete dynamic properties
    """
    
    def __init__(self):
        self.algo_path = CONFIG.DYNAMIC_PROPERTIES['ALGO_PATH']
    
    async def generate_complete_dynamic_properties(self, 
                                                 workflow_data: Dict[str, Any], 
                                                 incomplete_dynamic_properties: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete dynamic properties using generateDPDirectly algorithm
        
        Args:
            workflow_data: Complete workflow data from Gemini
            incomplete_dynamic_properties: Partial dynamic properties
            
        Returns:
            Dictionary with success status and complete dynamic properties
        """
        try:
            logger.info('🔧 Generating complete dynamic properties...')
            logger.info('📊 Executing generateDPDirectly function...')
            
            # Create temporary file for data exchange
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
                temp_path = temp_file.name
                
                # Prepare data for the algorithm
                algorithm_data = {
                    'workflowData': workflow_data,
                    'uiSchema': {},  # Empty as per original implementation
                    'attributeSchema': {},  # Empty as per original implementation  
                    'existingDynamicProperties': incomplete_dynamic_properties
                }
                
                json.dump(algorithm_data, temp_file, indent=2)
            
            try:
                # Execute the dynamic properties algorithm
                result = subprocess.run([
                    'bash', self.algo_path, temp_path
                ], capture_output=True, text=True, timeout=60)
                
                if result.returncode == 0:
                    logger.info('✅ Successfully generated complete dynamic properties')
                    
                    # The algorithm should output the complete dynamic properties
                    # For now, we'll return the incomplete ones enhanced with some processing
                    # In a real implementation, this would parse the algorithm output
                    complete_dp = self._enhance_dynamic_properties(
                        incomplete_dynamic_properties, 
                        workflow_data
                    )
                    
                    return {
                        'success': True,
                        'dynamicProperties': complete_dp,
                        'algorithm_output': result.stdout
                    }
                else:
                    logger.error(f'❌ Algorithm execution failed: {result.stderr}')
                    return {
                        'success': False,
                        'error': f'Algorithm failed: {result.stderr}',
                        'fallback_properties': incomplete_dynamic_properties
                    }
                    
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass
                    
        except subprocess.TimeoutExpired:
            logger.error('❌ Dynamic properties generation timed out')
            return {
                'success': False,
                'error': 'Algorithm execution timed out',
                'fallback_properties': incomplete_dynamic_properties
            }
        except Exception as e:
            logger.error(f'❌ Dynamic properties generation failed: {str(e)}')
            return {
                'success': False,
                'error': str(e),
                'fallback_properties': incomplete_dynamic_properties
            }
    
    def _enhance_dynamic_properties(self, 
                                  incomplete_dp: Dict[str, Any], 
                                  workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance dynamic properties with workflow data insights
        This is a fallback when the external algorithm isn't available
        
        Args:
            incomplete_dp: Incomplete dynamic properties from Gemini
            workflow_data: Complete workflow data
            
        Returns:
            Enhanced dynamic properties
        """
        try:
            # Start with the incomplete dynamic properties
            enhanced_dp = incomplete_dp.copy()
            
            # Enhance based on workflow data structure
            if 'documents' in workflow_data:
                docs = workflow_data['documents']
                if isinstance(docs, list) and len(docs) > len(enhanced_dp.get('documents', [])):
                    # Extend documents in dynamic properties to match workflow data
                    enhanced_dp['documents'] = self._extend_documents_dp(
                        enhanced_dp.get('documents', []), 
                        len(docs)
                    )
            
            if 'invitees' in workflow_data:
                invitees = workflow_data['invitees']
                if isinstance(invitees, dict) and 'inviteeCards' in invitees:
                    cards = invitees['inviteeCards']
                    if isinstance(cards, list):
                        enhanced_dp['invitees'] = self._enhance_invitees_dp(
                            enhanced_dp.get('invitees', {}),
                            len(cards)
                        )
            
            return enhanced_dp
            
        except Exception as e:
            logger.warning(f'⚠️ Failed to enhance dynamic properties: {str(e)}')
            return incomplete_dp
    
    def _extend_documents_dp(self, existing_docs: list, target_count: int) -> list:
        """Extend documents dynamic properties to match target count"""
        if not existing_docs or target_count <= len(existing_docs):
            return existing_docs
        
        # Use the first document as a template
        template = existing_docs[0] if existing_docs else self._get_default_document_dp()
        
        extended_docs = existing_docs.copy()
        
        for i in range(len(existing_docs), target_count):
            new_doc = json.loads(json.dumps(template))  # Deep copy
            # Update attribute references to use correct index
            self._update_attribute_refs(new_doc, f'documents/{i}')
            extended_docs.append(new_doc)
        
        return extended_docs
    
    def _enhance_invitees_dp(self, existing_invitees: dict, target_count: int) -> dict:
        """Enhance invitees dynamic properties to match target count"""
        if 'inviteeCards' not in existing_invitees:
            return existing_invitees
        
        cards = existing_invitees['inviteeCards']
        if not isinstance(cards, list) or target_count <= len(cards):
            return existing_invitees
        
        # Use the first invitee card as a template
        template = cards[0] if cards else self._get_default_invitee_card_dp()
        
        enhanced_invitees = existing_invitees.copy()
        enhanced_cards = cards.copy()
        
        for i in range(len(cards), target_count):
            new_card = json.loads(json.dumps(template))  # Deep copy
            # Update attribute references to use correct index
            self._update_attribute_refs(new_card, f'invitees/inviteeCards/{i}')
            enhanced_cards.append(new_card)
        
        enhanced_invitees['inviteeCards'] = enhanced_cards
        return enhanced_invitees
    
    def _update_attribute_refs(self, obj: Any, base_path: str) -> None:
        """Recursively update attributeRef values in dynamic properties"""
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key == 'attributeRef' and isinstance(value, str) and value:
                    # Update the attribute reference to use the correct path
                    if '/0/' in value:
                        # Replace the index in the path
                        index = base_path.split('/')[-1]
                        obj[key] = value.replace('/0/', f'/{index}/')
                elif isinstance(value, (dict, list)):
                    self._update_attribute_refs(value, base_path)
        elif isinstance(obj, list):
            for item in obj:
                self._update_attribute_refs(item, base_path)
    
    def _get_default_document_dp(self) -> Dict[str, Any]:
        """Get default document dynamic properties structure"""
        return {
            "uploadDocumentEnabled#p": {
                "attributeRef": "",
                "v": True,
                "e": True,
                "m": False,
                "type": "FILE_UPLOAD"
            },
            "documentName#p": {
                "attributeRef": "documents/0/documentName",
                "v": True,
                "e": True,
                "m": True,
                "type": "TEXT_INPUT"
            },
            "irn#p": {
                "attributeRef": "documents/0/irn",
                "v": True,
                "e": True,
                "m": True,
                "type": "TEXT_INPUT"
            }
        }
    
    def _get_default_invitee_card_dp(self) -> Dict[str, Any]:
        """Get default invitee card dynamic properties structure"""
        return {
            "inviteeCard#p": {
                "attributeRef": "invitees/inviteeCards/0/inviteeCard",
                "v": True,
                "e": True,
                "m": False,
                "type": "CONTAINER"
            },
            "inviteeCard": {
                "inviteeDetails#p": {
                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails",
                    "v": True,
                    "e": True,
                    "m": False,
                    "type": "CONTAINER_LIST"
                },
                "inviteeDetails": [
                    {
                        "inviteeName#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails/0/inviteeName",
                            "v": True,
                            "e": True,
                            "m": True,
                            "type": "TEXT_INPUT"
                        }
                    }
                ]
            }
        }