"""
Gemini AI Service
Python port of gemini.js - Handles natural language processing with hardcoded API key
"""

import requests
import json
import logging
import re
from typing import Dict, Any

from config import CONFIG

logger = logging.getLogger(__name__)

class GeminiService:
    """
    Gemini AI service for natural language workflow processing
    Converts user requirements into structured workflow JSON
    """
    
    def __init__(self):
        self.base_url = CONFIG.GEMINI['BASE_URL']
        self.api_key = CONFIG.GEMINI['API_KEY']
        self.model = CONFIG.GEMINI['MODEL']
        self.session = requests.Session()
        self.session.timeout = CONFIG.DEFAULTS['TIMEOUT_SECONDS']
    
    async def process_natural_language(self, user_requirement: str) -> Dict[str, Any]:
        """
        Process natural language requirement using Gemini AI
        
        Args:
            user_requirement: Natural language description of workflow needs
            
        Returns:
            Dictionary with success status and parsed workflow data
        """
        try:
            logger.info('🤖 Processing with Gemini AI...')
            logger.info(f'📝 User requirement: {user_requirement[:100]}...')
            
            prompt = self._build_comprehensive_prompt(user_requirement)
            
            url = f"{self.base_url}/v1beta/models/{self.model}:generateContent"
            params = {'key': self.api_key}
            
            payload = {
                'contents': [{
                    'parts': [{
                        'text': prompt
                    }]
                }],
                'generationConfig': {
                    'temperature': 0.1,
                    'topK': 1,
                    'topP': 1,
                    'maxOutputTokens': 8192,
                }
            }
            
            response = self.session.post(url, params=params, json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            if not (data and 'candidates' in data and 
                   len(data['candidates']) > 0 and
                   'content' in data['candidates'][0] and
                   'parts' in data['candidates'][0]['content'] and
                   len(data['candidates'][0]['content']['parts']) > 0 and
                   'text' in data['candidates'][0]['content']['parts'][0]):
                raise Exception('Invalid response from Gemini API - missing expected structure')
            
            generated_text = data['candidates'][0]['content']['parts'][0]['text']
            parsed_data = self._parse_gemini_response(generated_text)
            
            logger.info('✅ Gemini processing completed successfully')
            
            return {
                'success': True,
                'data': parsed_data
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Gemini request failed: {str(e)}')
            error_msg = str(e)
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    error_msg = error_data.get('error', {}).get('message', str(e))
                except:
                    error_msg = f"HTTP {e.response.status_code}: {str(e)}"
            
            return {
                'success': False,
                'error': error_msg
            }
        except Exception as e:
            logger.error(f'❌ Gemini processing failed: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    def _build_comprehensive_prompt(self, user_requirement: str) -> str:
        """Build generic workflow generation prompt for Gemini AI"""
        return f"""You are a workflow generation AI that creates minimal JSON structures for document signing workflows.

IMPORTANT: Generate ONLY valid JSON in your response. No markdown blocks, no explanations, no additional text.

User Requirement: "{user_requirement}"

ANALYZE the requirement and extract:
- Number of documents needed
- Document names (or create generic names)
- Number of invitees/signers needed
- Invitee names (or create generic names)
- Map specific points of the requirement with objects or parameters of the JSON. The object and parameter names of JSON are self explanatory, so mapping should be easy. 
- In the dynamic property object past of the JSON, e corresponds to editability, v corresponds to visibility, and m corresponds to mandatory nature

GENERATE JSON with this EXACT minimal structure (some objects may be excluded depending on  the requirements):

{{
  "dynamicProperties": {{
    "invitees#p": {
            "attributeRef": "invitees",
            "v": true,
            "e": true,
            "m": false,
            "type": "CONTAINER"
        },
        "invitees": {
            "setSigningOrder#p": {
                "attributeRef": "invitees/setSigningOrder",
                "v": true,
                "e": true,
                "m": false,
                "type": "TOGGLE"
            },
            "inviteeCards#p": {
                "attributeRef": "invitees/inviteeCards",
                "v": true,
                "e": true,
                "m": false,
                "type": "INVITEE_LIST"
            },
            "inviteeCards": [
                // For each invitee
                {
                    "inviteeCard#p": {
                        "attributeRef": "invitees/inviteeCards/0/inviteeCard",
                        "v": true,
                        "e": true,
                        "m": false,
                        "type": "INVITEE_CARD"
                    },
                    "inviteeCard": {
                        "inviteeType#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeType",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "DROPDOWN"
                        },
                        "inviteeGroupName#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeGroupName",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "TEXT_INPUT"
                        },
                        "inviteeDetails#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "CONTAINER_LIST"
                        },
                        "inviteeDetails": [
                            {
                                "inviteeName#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails/0/inviteeName",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TEXT_INPUT"
                                },
                                "inviteeLabel#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails/0/inviteeLabel",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TEXT_INPUT"
                                },
                                "inviteeEmail#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails/0/inviteeEmail",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TEXT_INPUT"
                                },
                                "inviteeNumber#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails/0/inviteeNumber",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TEXT_INPUT"
                                },
                                "deleteGroupInvitee#p": {
                                    "attributeRef": "",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "BUTTON"
                                }
                            }
                            // invitee name, email and phone properties can be configured in the above array of objects
                        ],
                        "inviteeGroupThreshold#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeGroupThreshold",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "DROPDOWN"
                        },
                        "addGroupInvitee#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeDetails",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "BUTTON"
                        },
                        "combinations#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "CONTAINER_LIST"
                        },
                        "combinations": [
                            {
                                "combinationSettings#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "CONTAINER"
                                },
                                "combinationSettings": {
                                    "esignTypes#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "CONTAINER"
                                    },
                                    "esignTypes": {
                                        "aadharEsign#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "ACCORDION"
                                        },
                                        "aadharEsign": {
                                            "aadharEsignEnabled#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/aadharEsignEnabled",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "ACCORDION_HEADER"
                                            },
                                            "addharEsignConfig#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "CONTAINER"
                                            },
                                            "addharEsignConfig": {
                                                "aadhaarOtp#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarOtp",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarBio#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarBio",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarIris#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarIris",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarFace#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarFace",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarSetMaxRetryAttempts#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarSetMaxRetryAttempts",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarMaxRetryAttempts#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarMaxRetryAttempts",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "DROPDOWN"
                                                },
                                                "aadhaarVerifyCertificateDetails#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyCertificateDetails",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "aadhaarVerifyName#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyName",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TOGGLE"
                                                },
                                                "aadhaarSmartNameVerifySection#p": {
                                                    "attributeRef": "",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CONTAINER"
                                                },
                                                "aadhaarSmartNameVerifySection": {
                                                    "aadhaarSmartNameVerify#p": {
                                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarSmartNameVerify",
                                                        "v": true,
                                                        "e": true,
                                                        "m": false,
                                                        "type": "TOGGLE"
                                                    }
                                                },
                                                "aadhaarVerifyYob#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyYob",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                },
                                                "aadhaarVerifyState#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyState",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                },
                                                "aadhaarVerifyPincode#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyPincode",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                },
                                                "aadhaarVerifyGender#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/aadharEsign/addharEsignConfig/aadhaarVerifyGender",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "DROPDOWN"
                                                }
                                            }
                                        },
                                        "virtualEsign#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "ACCORDION"
                                        },
                                        "virtualEsign": {
                                            "virtualEsignEnabled#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignEnabled",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "ACCORDION_HEADER"
                                            },
                                            "virtualEsignConfig#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignConfig",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "CONTAINER"
                                            },
                                            "virtualEsignConfig": {
                                                "virtualDrawSignature#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignConfig/virtualDrawSignature",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "virtualSelect#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignConfig/virtualSelect",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "virtualFingerprint#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignConfig/virtualFingerprint",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "virtualSignUpload#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/virtualEsign/virtualEsignConfig/virtualSignUpload",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                }
                                            }
                                        },
                                        "dscToken#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "ACCORDION"
                                        },
                                        "dscToken": {
                                            "enableDscToken#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/enableDscToken",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "ACCORDION_HEADER"
                                            },
                                            "dscTokenConfig#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "CONTAINER"
                                            },
                                            "dscTokenConfig": {
                                                "dscVerifyCertificateDetails#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig/dscVerifyCertificateDetails",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "dscVerifyName#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig/dscVerifyName",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "dscSmartNameVerify#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig/dscSmartNameVerify",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "CHECKBOX"
                                                },
                                                "dscVerifyPincode#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig/dscVerifyPincode",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                },
                                                "dscVerifyState#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/dscToken/dscTokenConfig/dscVerifyState",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                }
                                            }
                                        },
                                        "automatedEsign#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/automatedEsign",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "ACCORDION"
                                        },
                                        "automatedEsign": {
                                            "enableAutomatedSign#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/automatedEsign/enableAutomatedSign",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "ACCORDION_HEADER"
                                            },
                                            "automatedSignConfig#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/automatedEsign/automatedSignConfig",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "CONTAINER"
                                            },
                                            "automatedSignConfig": {
                                                "automatedSignProfile#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/automatedEsign/automatedSignConfig/automatedSignProfile",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "DROPDOWN"
                                                },
                                                "automatedSignPassword#p": {
                                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/automatedEsign/automatedSignConfig/automatedSignPassword",
                                                    "v": true,
                                                    "e": true,
                                                    "m": false,
                                                    "type": "TEXT_INPUT"
                                                }
                                            }
                                        },
                                        "docSign#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/docSign",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "CONTAINER"
                                        },
                                        "docSign": {
                                            "enableDocSigner#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/esignTypes/docSign/enableDocSigner",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "TOGGLE"
                                            }
                                        },
                                    }
                                    // The properties of eSign types can be set in the above object esignTypes 
                                    "signatureAppearance#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "CONTAINER"
                                    },
                                    "signatureAppearance": {
                                        "allowEditingNameInSigningJourney#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance/allowEditingNameInSigningJourney",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "TOGGLE"
                                        },
                                        "displayNameInSignatureAppearances#p": {
                                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance/displayNameInSignatureAppearances",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "TOGGLE"
                                        },
                                        "requireOrgSealSection#p": {
                                            "attributeRef": "",
                                            "v": true,
                                            "e": true,
                                            "m": false,
                                            "type": "CONTAINER"
                                        },
                                        "requireOrgSealSection": {
                                            "requireOrgSeal#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance/requireOrgSeal",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "TOGGLE"
                                            },
                                            "orgNameInSeal#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance/orgNameInSeal",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "TEXT_INPUT"
                                            },
                                            "orgSealType#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/combinationSettings/signatureAppearance/orgSealType",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "RADIO_GROUP"
                                            }
                                        }
                                    }
                                },
                                "assignDocument#p": {
                                    "attributeRef": "",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "BUTTON"
                                },
                                "assignedDocuments#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/assignedDocuments",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "MODAL"
                                },
                                "assignedDocuments": {
                                    "assignDocumentCheckboxes#p": {
                                        "attributeRef": "",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "CHECKBOX_GROUP"
                                    },
                                    "assignDocumentCheckboxes": [
                                        {
                                            "role#p": {
                                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/combinations/0/assignedDocuments/0/role",
                                                "v": true,
                                                "e": true,
                                                "m": false,
                                                "type": "RADIO_GROUP"
                                            }
                                        }
                                    ]
                                }
                            }
                        ],
                        "inviteeSettings#p": {
                            "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "CONTAINER"
                        },
                        "inviteeSettings": {
                            },
                            "securityOptions#p": {
                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions",
                                "v": true,
                                "e": true,
                                "m": false,
                                "type": "CONTAINER"
                            },
                            "securityOptions": {
                                "oneFa#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/oneFa",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TOGGLE"
                                },
                                "twoFa#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/twoFa",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TOGGLE"
                                },
                                "enableGpsSection#p": {
                                    "attributeRef": "",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "CONTAINER"
                                },
                                "enableGpsSection": {
                                    "enableGps#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/enableGps",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "TOGGLE"
                                    },
                                },
                                "enableFaceCaptureSection#p": {
                                    "attributeRef": "",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "CONTAINER"
                                },
                                "enableFaceCaptureSection": {
                                    "faceCapture#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/faceCapture",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "TOGGLE"
                                    },
                                    "faceCaptureLiveliness#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/faceCaptureLiveliness",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "CHECKBOX"
                                    },
                                    "smartUserLiveliness#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/smartUserLiveliness",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "RADIO_GROUP"
                                    },
                                    "smartUserLivelinessRetryAttempts#p": {
                                        "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/securityOptions/smartUserLivelinessRetryAttempts",
                                        "v": true,
                                        "e": true,
                                        "m": false,
                                        "type": "DROPDOWN"
                                    }
                                }
                            },
                            "notifications#p": {
                                "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/notifications",
                                "v": true,
                                "e": true,
                                "m": false,
                                "type": "CONTAINER"
                            },
                            "notifications": {
                                "enableSmsNotifications#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/notifications/enableSmsNotifications",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TOGGLE"
                                },
                                "enableEmailNotifications#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/notifications/enableEmailNotifications",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TOGGLE"
                                },
                                "enableWhatsappNotifications#p": {
                                    "attributeRef": "invitees/inviteeCards/0/inviteeCard/inviteeSettings/notifications/enableWhatsappNotifications",
                                    "v": true,
                                    "e": true,
                                    "m": false,
                                    "type": "TOGGLE"
                                }
                            }
                        }
                    }
                }
            ],
            "addInvitee#p": {
                "attributeRef": "",
                "v": true,
                "e": true,
                "m": false,
                "type": "BUTTON"
                // Button for CC addition
            },
            "addCC#p": {
                "attributeRef": "",
                "v": true,
                "e": true,
                "m": false,
                "type": "BUTTON"
                // Button for CC addition
            }
        },
    "documents#p": {{
      "attributeRef": "documents",
      "v": true,
      "e": true,
      "m": false,
      "type": "TAB_LIST"
    }},
    "documents": [
      // For each document, create ONLY this minimal structure:
      {{
        "documentName#p": {{
          "attributeRef": "documents/0/documentName",
          "v": true,
          "e": true,
          "m": false,
          "type": "TEXT_INPUT"
        }},
        "irn#p": {{
            "attributeRef": "documents/0/irn",
            "v": true,
            "e": true,
            "m": false,
            "type": "TEXT_INPUT"
            // irn is Internal Reference Number
                }}
      }}
      // Repeat for document 1, 2, etc. with correct attributeRef paths
    ]

  }},
  "workflowData": {{
    "documents": [
      // For each document:
      {{
        "id": "document1",
        "documentName": "Actual Document Name From Requirement",
        "subDocuments": [],
        "stamps": {{
          "mergedDocumentStamp": true,
          "stampSeries": {{
            "stampSeriesEnabled": false,
            "seriesConfig": [{{}}]
          }}
        }}
      }}
    ],
    "invitees": {{
      "preventChangesToSigningOrder": false,
      "setSigningOrder": true,
      "inviteeCards": [
        // For each invitee:
        {{
          "id": "invitee1",
          "inviteeCard": {{
            "id": "signer1",
            "inviteeType": "signer",
            "combinations": [
              {{
                "id": "uuid",
                "assignedDocuments": [
                  // Assign to ALL documents:
                  {{
                    "role": "signer",
                    "documentReference": "/documents/0"
                  }},
                  {{
                    "role": "signer", 
                    "documentReference": "/documents/1"
                  }}
                  // Continue for all documents
                ]
                "combinationSettings": {
                  "esignTypes": {
                    "aadharEsign": {
                      "aadharEsignEnabled": false,
                      "addharEsignConfig": {
                        "aadhaarOtp": false,
                        "aadhaarBio": false,
                        "aadhaarIris": false,
                        "aadhaarFace": false,
                        "aadhaarSetMaxRetryAttempts": false,
                        "aadhaarMaxRetryAttempts": 0
                      }
                    },
                    "virtualEsign": {
                      "virtualEsignEnabled": true,
                      "virtualEsignConfig": {
                        "virtualDrawSignature": true,
                        "virtualSelect": false,
                        "virtualFingerprint": false,
                        "virtualSignUpload": false
                      }
                    },
                    "dscToken": {
                      "enableDscToken": false,
                      "dscTokenConfig": {
                        "dscVerifyCertificateDetails": false,
                        "dscVerifyName": false,
                        "dscSmartNameVerify": false,
                        "dscVerifyYob": 0,
                        "dscVerifyState": "",
                        "dscVerifyPincode": 0,
                        "dscVerifyGender": "Fixed value"
                      }
                    },
                    "automatedEsign": {
                      "enableAutomatedSign": false,
                      "automatedSignConfig": {
                        "automatedSignProfile": "",
                        "automatedSignPassword": ""
                      }
                    },
                    "docSign": {
                      "enableDocSigner": false
                    },
                  },
                  "reviewer": {
                    "reviewerResponseInAuditTrail": false,
                    "requireOtpForReview": false
                  }
                }
              }}
            ],

            "inviteeDetails": [
              {{
                "inviteeName": "Actual Invitee Name From Requirement, else blank",
                "inviteeEmail": "Actual Invitee Email from requirements, else blank",
                "inviteeNumber": "Actual Invitee Phone Number from requirements, else blank"
              }}
            ],
            "inviteeSettings": {
                "notifications": {
                    "enableEmailNotifications": false,
                    "enableSmsNotifications": false,
                    "enableWhatsappNotifications": false
                },
                "securityOptions": {
                    "oneFa": false,
                    "twoFa": false,
                    "enableGps": false,
                    "faceCapture": false,
                    "faceCaptureLiveliness": false,
                    "smartUserLiveliness": "",
                    "smartUserLivelinessRetryAttempts": 0,
                    "faceCaptureMatch": false,
                    "faceMatchImage": {
                        "fileName": "",
                        "fileSize": 0,
                        "fileType": "JPG",
                        "mediaId": ""
                    },
                    "faceMatchRetryAttempts": 0,
                },
                "certificateVerification": {
                    "aadhaarVerifyCertificateDetails": [
                    {
                        "aadhaarVerifyName": false,
                        "aadhaarSmartNameVerify": false,
                        "aadhaarVerifyYob": "",
                        "aadhaarVerifyState": "",
                        "aadhaarVerifyTitle": "",
                        "aadhaarVerifyPincode": ,
                        "aadhaarVerifyGender": "" // If male then M, if Femail then F, if other then T
                    }
                    ],
                    "dscVerifyCertificateDetails": [
                    {
                        "dscVerifyName": false,
                        "dscSmartNameVerify": false,
                        "dscVerifyPincode": ,
                        "dscVerifyState": ""
                    }
                    ]
                }
                }
            "inviteeSigningLevel": 1
          }}
        }}
        // Repeat with invitee2/signer2 and signingLevel: 2, etc.
      ]
    }}
  }}
}}

CRITICAL RULES:
1. MINIMAL dynamic properties - only documents#p and documentName#p entries
2. Simple stamps: only mergedDocumentStamp: true and basic stampSeries
3. Sequential signing levels: 1, 2, 3...
4. ALL invitees sign ALL documents (full document reference list for each unless specified otherwise)
5. Use simple IDs: document1/document2, invitee1/invitee2, signer1/signer2
6. Extract actual names from user requirement
7. Generate ONLY the JSON - no other text
8. Incase an invitee is assigned signType aadhaar and virtual, then rest of the signType objects (such as visualSign, quickSign) need not be added.

Generate the complete JSON now:"""
    
    def _parse_gemini_response(self, text: str) -> Dict[str, Any]:
        """
        Parse Gemini response text into JSON
        
        Args:
            text: Raw text response from Gemini
            
        Returns:
            Parsed JSON data
            
        Raises:
            Exception: If parsing fails
        """
        try:
            # Extract JSON from response (handle any markdown blocks or extra text)
            json_match = re.search(r'\{[\s\S]*\}', text)
            if not json_match:
                raise Exception('No JSON found in Gemini response')
            
            json_text = json_match.group(0)
            parsed = json.loads(json_text)
            
            # Validate required structure
            if 'dynamicProperties' not in parsed or 'workflowData' not in parsed:
                raise Exception('Missing required fields (dynamicProperties or workflowData) in Gemini response')
            
            return parsed
            
        except json.JSONDecodeError as e:
            raise Exception(f'Invalid JSON in Gemini response: {str(e)}')
        except Exception as e:
            raise Exception(f'Failed to parse Gemini response: {str(e)}')