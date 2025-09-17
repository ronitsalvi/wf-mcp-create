#!/usr/bin/env python3
"""
Run workflow journey with comprehensive logging of all requests and responses
Logs everything to example-delete-1_1 folder
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import existing MCP server
from mcp_server import mcp

LOG_DIR = "example-delete-1_1"

def log_data(filename: str, data: dict, prefix: str = ""):
    """Log data to JSON file with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if prefix:
        filename = f"{prefix}_{filename}"
    
    filepath = os.path.join(LOG_DIR, f"{timestamp}_{filename}")
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    
    print(f"📁 Logged: {filepath}")
    return filepath

def log_text(filename: str, text: str, prefix: str = ""):
    """Log text to file"""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if prefix:
        filename = f"{prefix}_{filename}"
    
    filepath = os.path.join(LOG_DIR, f"{timestamp}_{filename}")
    
    with open(filepath, 'w') as f:
        f.write(text)
    
    print(f"📁 Logged: {filepath}")
    return filepath

async def run_logged_journey():
    """Run the complete workflow journey with comprehensive logging"""
    
    prompt = "Create a workflow with 3 documents- A, B, C and 2 invitees with names Ronit and Sachin."
    
    print("🚀 Starting Logged Workflow Journey")
    print("=" * 60)
    print(f"📝 Prompt: {prompt}")
    print(f"📁 Log Directory: {LOG_DIR}")
    print("=" * 60)
    
    # Log the initial request
    initial_request = {
        "prompt": prompt,
        "timestamp": datetime.now().isoformat(),
        "journey_type": "create_workflow",
        "expected_documents": ["A", "B", "C"],
        "expected_invitees": ["Ronit", "Sachin"]
    }
    log_data("initial_request.json", initial_request)
    
    start_time = time.time()
    
    try:
        print("\n🔄 Executing workflow creation...")
        
        # Execute the workflow using existing MCP implementation
        result = await mcp.call_tool('create_workflow', 
            user_requirement=prompt,
            bearer_token=""
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Log the final result
        final_result = {
            "result": result,
            "duration_seconds": duration,
            "timestamp": datetime.now().isoformat(),
            "success": result.get('success', False)
        }
        log_data("final_result.json", final_result)
        
        # Create summary report
        summary = {
            "journey_summary": {
                "prompt": prompt,
                "success": result.get('success', False),
                "workflow_id": result.get('workflow_id'),
                "workflow_version": result.get('workflow_version'),
                "final_version": result.get('final_version'),
                "approval_status": result.get('approval_status'),
                "error": result.get('error'),
                "duration": f"{duration:.2f} seconds",
                "timestamp": datetime.now().isoformat()
            },
            "steps_completed": result.get('steps', {}),
            "expected_vs_actual": {
                "expected_documents": 3,
                "expected_invitees": 2,
                "document_names": ["A", "B", "C"],
                "invitee_names": ["Ronit", "Sachin"]
            }
        }
        log_data("journey_summary.json", summary)
        
        # Display results
        print("\n" + "=" * 60)
        print("📋 JOURNEY RESULTS")
        print("=" * 60)
        
        if result.get('success'):
            print(f"✅ Success: {result['success']}")
            print(f"🆔 Workflow ID: {result.get('workflow_id')}")
            print(f"📄 Version: {result.get('workflow_version')}")
            print(f"🎯 Final Status: {result.get('approval_status')}")
            print(f"⏱️  Duration: {duration:.2f} seconds")
            
            # Show completed steps
            steps = result.get('steps', {})
            print(f"\n✅ Completed Steps:")
            for step_name, completed in steps.items():
                status = "✓" if completed else "✗"
                print(f"   {status} {step_name.replace('_', ' ').title()}")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        print("\n" + "=" * 60)
        print(f"📁 All logs saved to: {LOG_DIR}/")
        print("📋 Check journey_summary.json for complete details")
        print("=" * 60)
        
        return result
        
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        
        # Log the error
        error_result = {
            "error": str(e),
            "duration_seconds": duration,
            "timestamp": datetime.now().isoformat(),
            "success": False
        }
        log_data("error_result.json", error_result)
        
        print(f"\n❌ Journey failed: {str(e)}")
        print(f"⏱️  Duration before failure: {duration:.2f} seconds")
        print(f"📁 Error logged to: {LOG_DIR}/")
        
        raise

if __name__ == "__main__":
    asyncio.run(run_logged_journey())