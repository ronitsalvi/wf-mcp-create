#!/usr/bin/env python3
"""
Quick script to analyze what Gemini is currently generating
"""
import asyncio
import sys
import os
import json

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.gemini_service import GeminiService

async def analyze_current_output():
    """Test what Gemini generates with current prompt"""
    
    # User requirement from the test
    user_requirement = "Create a workflow with 2 documents, with names A and B and 2 invitees with names Ronit and Sachin. Both invitees should have eSign type Aadhaar enabled and locked"
    
    # Initialize Gemini service
    gemini_service = GeminiService()
    
    print("🔍 Analyzing current Gemini output...")
    print(f"📝 User requirement: {user_requirement}")
    print(f"🤖 Model: {gemini_service.model}")
    print("-" * 80)
    
    try:
        # Generate workflow JSON
        result = await gemini_service.generate_workflow_json(user_requirement)
        
        if result["success"]:
            data = result["data"]
            raw_response = result.get("raw_response", "")
            
            print("✅ SUCCESS")
            print(f"📊 Raw response length: {len(raw_response)} characters")
            print(f"📋 Parsed data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            
            # Analyze structure
            if isinstance(data, dict):
                print("\n🔍 STRUCTURE ANALYSIS:")
                
                # Check dynamicProperties
                if "dynamicProperties" in data:
                    dp = data["dynamicProperties"]
                    print(f"   dynamicProperties keys: {list(dp.keys())}")
                    
                    # Check for required API sections
                    required_sections = {
                        "documents#p": "documents#p" in dp,
                        "documents": "documents" in dp,
                        "workflowConfig#p": "workflowConfig#p" in dp,
                        "workflowConfig": "workflowConfig" in dp,
                        "createScreen#p": "createScreen#p" in dp
                    }
                    
                    print("\n📋 REQUIRED API SECTIONS:")
                    for section, present in required_sections.items():
                        status = "✅" if present else "❌"
                        print(f"   {status} {section}")
                
                # Check workflowData
                if "workflowData" in data:
                    wd = data["workflowData"]
                    print(f"\n📄 workflowData keys: {list(wd.keys()) if isinstance(wd, dict) else 'Not a dict'}")
                    
                    if isinstance(wd, dict):
                        if "invitees" in wd:
                            invitees = wd["invitees"]
                            if isinstance(invitees, dict) and "inviteeCards" in invitees:
                                cards = invitees["inviteeCards"]
                                print(f"   🧑 Invitee cards: {len(cards) if isinstance(cards, list) else 'Not a list'}")
                                
                                if isinstance(cards, list) and len(cards) > 0:
                                    first_card = cards[0]
                                    if isinstance(first_card, dict) and "inviteeCard" in first_card:
                                        card_data = first_card["inviteeCard"]
                                        if isinstance(card_data, dict) and "combinations" in card_data:
                                            combinations = card_data["combinations"]
                                            if isinstance(combinations, list) and len(combinations) > 0:
                                                combo = combinations[0]
                                                if isinstance(combo, dict) and "combinationSettings" in combo:
                                                    settings = combo["combinationSettings"]
                                                    if isinstance(settings, dict) and "esignTypes" in settings:
                                                        esign = settings["esignTypes"]
                                                        print(f"   🔐 eSign types: {list(esign.keys()) if isinstance(esign, dict) else 'Not found'}")
                                                        
                                                        # Check aadhaar configuration
                                                        if isinstance(esign, dict) and "aadharEsign" in esign:
                                                            aadhaar = esign["aadharEsign"]
                                                            print(f"   📱 Aadhaar eSign configured: {bool(aadhaar)}")
                
                # Save detailed analysis
                analysis = {
                    "user_requirement": user_requirement,
                    "response_length": len(raw_response),
                    "parsed_successfully": True,
                    "structure_analysis": {
                        "has_dynamic_properties": "dynamicProperties" in data,
                        "has_workflow_data": "workflowData" in data,
                        "required_api_sections": required_sections
                    },
                    "raw_response_preview": raw_response[:2000] + "..." if len(raw_response) > 2000 else raw_response,
                    "parsed_data_sample": {
                        "dynamicProperties_keys": list(data.get("dynamicProperties", {}).keys()),
                        "workflowData_keys": list(data.get("workflowData", {}).keys()) if isinstance(data.get("workflowData"), dict) else None
                    }
                }
                
                # Save to file for detailed review
                with open("example-delete-1_1/current_gemini_analysis.json", "w") as f:
                    json.dump(analysis, f, indent=2)
                
                print(f"\n💾 Detailed analysis saved to: example-delete-1_1/current_gemini_analysis.json")
                
                print("\n🔍 MISSING SECTIONS IDENTIFIED:")
                missing_sections = [k for k, v in required_sections.items() if not v]
                if missing_sections:
                    for section in missing_sections:
                        print(f"   ❌ {section}")
                else:
                    print("   ✅ All required sections present!")
                    
            else:
                print("❌ Data is not a dictionary")
                
        else:
            print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"💥 ERROR: {str(e)}")

if __name__ == "__main__":
    asyncio.run(analyze_current_output())