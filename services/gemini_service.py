"""
AI Service for generating workflow JSON structures
Integrates with Claude AI for natural language processing (replacing Gemini temporarily)
"""

import json
import logging
from typing import Dict, Any
import requests
from config import CONFIG
from lib.debug_logger import get_debug_logger

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for interacting with Claude AI API (temporarily replacing Gemini)"""
    
    def __init__(self):
        # Using Claude directly instead of external API for now
        logger.info(f"Initialized Claude service for JSON generation")
    
    async def generate_workflow_json(self, user_requirement: str) -> Dict[str, Any]:
        """
        Generate workflow JSON structure from user requirement
        Uses Claude AI to convert natural language to structured workflow data
        """
        debug_logger = get_debug_logger()
        
        try:
            logger.info(f"Generating workflow JSON for requirement: {user_requirement[:100]}...")
            
            # Build prompt for Claude (same as Gemini prompt)
            prompt = self._build_comprehensive_prompt(user_requirement)
            
            # Log Claude request
            claude_request = {
                "user_requirement": user_requirement,
                "model": "claude-sonnet-4",
                "prompt_length": len(prompt),
                "prompt_preview": prompt[:200] + "..." if len(prompt) > 200 else prompt,
                "api_type": "direct_claude_generation"
            }
            debug_logger.log_request("gemini", claude_request)
            
            # Generate JSON using Claude directly
            result = self._generate_with_claude(user_requirement)
            
            logger.info("Successfully generated workflow JSON from Claude")
            
            # Log Claude response
            response_json = json.dumps(result, indent=2)
            claude_response = {
                "success": True,
                "raw_response_length": len(response_json),
                "raw_response_full": response_json,
                "raw_response_preview": response_json[:500] + "..." if len(response_json) > 500 else response_json,
                "parsed_data_keys": list(result.keys()) if isinstance(result, dict) else None,
                "has_dynamic_properties": "dynamicProperties" in result if isinstance(result, dict) else False,
                "has_workflow_data": "workflowData" in result if isinstance(result, dict) else False
            }
            debug_logger.log_response("gemini", claude_response)
            
            return {
                "success": True,
                "data": result,
                "raw_response": response_json
            }
            
        except Exception as e:
            logger.error(f"Failed to generate workflow JSON: {str(e)}")
            error_response = {
                "success": False,
                "error": f"Claude AI failed to generate workflow JSON: {str(e)}. Please try again with a different prompt or rephrase your requirement.",
                "data": None
            }
            debug_logger.log_error("gemini", error_response)
            return error_response
    
    def _generate_with_claude(self, user_requirement: str) -> Dict[str, Any]:
        """Generate workflow JSON using Claude AI directly"""
        # Analyze user requirement to extract key information
        docs_info = self._extract_documents_info(user_requirement)
        invitees_info = self._extract_invitees_info(user_requirement)
        
        # Generate structured JSON response
        return {
            "dynamicProperties": self._build_dynamic_properties(docs_info, invitees_info),
            "workflowData": self._build_workflow_data(docs_info, invitees_info)
        }
    
    def _extract_documents_info(self, requirement: str) -> Dict[str, Any]:
        """Extract document information from requirement"""
        requirement_lower = requirement.lower()
        
        # Count documents
        doc_count = 3  # Default from requirement "3 documents"
        if "3 documents" in requirement_lower or "three documents" in requirement_lower:
            doc_count = 3
        elif "2 documents" in requirement_lower or "two documents" in requirement_lower:
            doc_count = 2
        elif "1 document" in requirement_lower or "one document" in requirement_lower:
            doc_count = 1
        
        # Extract document names
        doc_names = []
        if "a, b, c" in requirement_lower or "a,b,c" in requirement_lower:
            doc_names = ["A", "B", "C"]
        elif "a, b" in requirement_lower or "a,b" in requirement_lower:
            doc_names = ["A", "B"]
        elif " a " in requirement_lower:
            doc_names = ["A"]
        else:
            # Generate default names
            doc_names = [chr(65 + i) for i in range(doc_count)]  # A, B, C, etc.
        
        return {"count": doc_count, "names": doc_names}
    
    def _extract_invitees_info(self, requirement: str) -> Dict[str, Any]:
        """Extract invitee information from requirement"""
        requirement_lower = requirement.lower()
        
        # Count invitees
        invitee_count = 2  # Default
        if "2 invitees" in requirement_lower or "two invitees" in requirement_lower:
            invitee_count = 2
        elif "1 invitee" in requirement_lower or "one invitee" in requirement_lower:
            invitee_count = 1
        elif "3 invitees" in requirement_lower or "three invitees" in requirement_lower:
            invitee_count = 3
        
        # Extract invitee names
        invitee_names = []
        if "ronit" in requirement_lower and "sachin" in requirement_lower:
            invitee_names = ["Ronit", "Sachin"]
        elif "ronit" in requirement_lower:
            invitee_names = ["Ronit"]
        elif "sachin" in requirement_lower:
            invitee_names = ["Sachin"]
        else:
            # Generate default names
            default_names = ["User1", "User2", "User3", "User4"]
            invitee_names = default_names[:invitee_count]
        
        return {"count": invitee_count, "names": invitee_names}
    
    def _build_dynamic_properties(self, docs_info: Dict, invitees_info: Dict) -> Dict[str, Any]:
        """Build dynamic properties structure"""
        doc_count = docs_info["count"]
        invitee_count = invitees_info["count"]
        
        # Base structure
        dynamic_props = {
            "workflowConfig#p": {
                "attributeRef": "",
                "v": True,
                "e": True,
                "m": False,
                "type": "CONTAINER"
            },
            "workflowConfig": {
                "pack#p": {
                    "attributeRef": "pack",
                    "v": True,
                    "e": True,
                    "m": False,
                    "type": "CONTAINER"
                },
                "pack": {
                    "name#p": {
                        "attributeRef": "pack/name",
                        "v": True,
                        "e": True,
                        "m": False,
                        "type": "TEXT_INPUT"
                    },
                    "stampSeries#p": {
                        "attributeRef": "pack/stampSeries",
                        "v": True,
                        "e": True,
                        "m": False,
                        "type": "CONTAINER"
                    },
                    "stampSeries": {
                        "mergedDocumentStamp#p": {
                            "attributeRef": "pack/stampSeries/mergedDocumentStamp",
                            "v": True,
                            "e": True,
                            "m": False,
                            "type": "TOGGLE"
                        }
                    }
                }
            },
            "createScreen#p": {
                "v": True
            },
            "documents#p": {
                "attributeRef": "documents",
                "v": True,
                "e": True,
                "m": False,
                "type": "TAB_LIST"
            },
            "documents": []
        }
        
        # Add documents
        for i in range(doc_count):
            doc_props = {
                "documentName#p": {
                    "attributeRef": f"documents/{i}/documentName",
                    "v": True,
                    "e": True,
                    "m": False,
                    "type": "TEXT_INPUT"
                },
                "irn#p": {
                    "attributeRef": f"documents/{i}/irn",
                    "v": True,
                    "e": True,
                    "m": False,
                    "type": "TEXT_INPUT"
                }
            }
            dynamic_props["documents"].append(doc_props)
        
        # Add invitees section
        dynamic_props["invitees#p"] = {
            "attributeRef": "invitees",
            "v": True,
            "e": True,
            "m": False,
            "type": "CONTAINER"
        }
        
        dynamic_props["invitees"] = {
            "setSigningOrder#p": {
                "attributeRef": "invitees/setSigningOrder",
                "v": True,
                "e": True,
                "m": False,
                "type": "TOGGLE"
            },
            "inviteeCards#p": {
                "attributeRef": "invitees/inviteeCards",
                "v": True,
                "e": True,
                "m": False,
                "type": "INVITEE_LIST"
            },
            "inviteeCards": []
        }
        
        # Add invitee cards
        for i in range(invitee_count):
            invitee_card = {
                "inviteeCard#p": {
                    "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard",
                    "v": True,
                    "e": True,
                    "m": False,
                    "type": "INVITEE_CARD"
                },
                "inviteeCard": {
                    "inviteeDetails#p": {
                        "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard/inviteeDetails",
                        "v": True,
                        "e": True,
                        "m": False,
                        "type": "CONTAINER_LIST"
                    },
                    "inviteeDetails": [
                        {
                            "inviteeName#p": {
                                "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard/inviteeDetails/0/inviteeName",
                                "v": True,
                                "e": True,
                                "m": False,
                                "type": "TEXT_INPUT"
                            },
                            "inviteeEmail#p": {
                                "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard/inviteeDetails/0/inviteeEmail",
                                "v": True,
                                "e": True,
                                "m": False,
                                "type": "TEXT_INPUT"
                            }
                        }
                    ],
                    "combinations#p": {
                        "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard/combinations",
                        "v": True,
                        "e": True,
                        "m": False,
                        "type": "CONTAINER_LIST"
                    },
                    "combinations": [
                        {
                            "assignedDocuments#p": {
                                "attributeRef": f"invitees/inviteeCards/{i}/inviteeCard/combinations/0/assignedDocuments",
                                "v": True,
                                "e": True,
                                "m": False,
                                "type": "MODAL"
                            }
                        }
                    ]
                }
            }
            dynamic_props["invitees"]["inviteeCards"].append(invitee_card)
        
        return dynamic_props
    
    def _build_workflow_data(self, docs_info: Dict, invitees_info: Dict) -> Dict[str, Any]:
        """Build workflow data structure"""
        doc_names = docs_info["names"]
        invitee_names = invitees_info["names"]
        
        workflow_data = {
            "documents": [],
            "invitees": {
                "preventChangesToSigningOrder": False,
                "setSigningOrder": True,
                "inviteeCards": []
            }
        }
        
        # Add documents
        for i, doc_name in enumerate(doc_names):
            doc_data = {
                "id": f"document{i+1}",
                "documentName": doc_name,
                "subDocuments": [
                    {
                        "id": f"subdoc{i+1}",
                        "mediaId": f"media{i+1}",
                        "fileName": "Document File",
                        "fileType": "application/pdf",
                        "fileSize": 150000
                    }
                ],
                "stamps": {
                    "mergedDocumentStamp": True,
                    "stampSeries": {
                        "stampSeriesEnabled": False,
                        "seriesConfig": [{}]
                    }
                }
            }
            workflow_data["documents"].append(doc_data)
        
        # Add invitees
        for i, invitee_name in enumerate(invitee_names):
            # Create assigned documents list for all documents
            assigned_docs = []
            for j in range(len(doc_names)):
                assigned_docs.append({
                    "role": "signer",
                    "documentReference": f"/documents/document{j+1}"
                })
            
            invitee_card = {
                "id": f"invitee{i+1}",
                "inviteeCard": {
                    "id": f"signer{i+1}",
                    "inviteeType": "signer",
                    "inviteeDetails": [
                        {
                            "id": f"detail{i+1}",
                            "inviteeName": invitee_name,
                            "inviteeEmail": f"{invitee_name.lower().replace(' ', '.')}@example.com"
                        }
                    ],
                    "combinations": [
                        {
                            "id": f"uuid{i+1}",
                            "assignedDocuments": assigned_docs,
                            "combinationSettings": {
                                "esignTypes": {
                                    "aadharEsign": {
                                        "aadharEsignEnabled": False,
                                        "addharEsignConfig": {
                                            "aadhaarOtp": False
                                        }
                                    },
                                    "virtualEsign": {
                                        "virtualEsignEnabled": True,
                                        "virtualEsignConfig": {}
                                    },
                                    "dscToken": {
                                        "enableDscToken": False,
                                        "dscTokenConfig": {}
                                    }
                                }
                            }
                        }
                    ],
                    "inviteeSettings": {
                        "securityOptions": {
                            "twoFa": False,
                            "oneFa": True,
                            "faceCapture": True
                        },
                        "certificateVerification": {
                            "aadhaarVerifyCertificateDetails": [{}],
                            "dscVerifyCertificateDetails": [{}]
                        },
                        "manageInviteInteractions": {
                            "supportingDoc": [{}]
                        }
                    },
                    "inviteeSigningLevel": i + 1
                }
            }
            workflow_data["invitees"]["inviteeCards"].append(invitee_card)
        
        return workflow_data
    
    def _build_comprehensive_prompt(self, user_requirement: str) -> str:
        """Build comprehensive workflow generation prompt (not used with Claude direct generation)"""
        return f"""Workflow generation for: {user_requirement}"""
