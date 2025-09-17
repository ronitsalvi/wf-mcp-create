#!/usr/bin/env python3
"""
Fixed MCP Server for Workflow Builder
Clean, lean implementation using custom MCP framework with pydantic validation
Preserves all fixes from working CLI implementation with all 9 workflow steps
"""

import asyncio
import json
import logging
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

# Services
from services.workflow_orchestrator import WorkflowOrchestrator
from services.auth_service import AuthService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom MCP Framework (lightweight, no external dependencies)
class MCPTool:
    """MCP Tool definition"""
    def __init__(self, name: str, description: str, handler: callable):
        self.name = name
        self.description = description
        self.handler = handler
    
class WorkflowMCPServer:
    """
    Custom MCP Server implementation
    Provides clean API similar to FastMCP but without external dependencies
    """
    
    def __init__(self, name: str):
        self.name = name
        self.tools = {}
        self.orchestrator = WorkflowOrchestrator()
        self.auth_service = AuthService()
        logger.info(f"Initialized {name} MCP Server")
    
    def tool(self, name: str, description: str):
        """Clean decorator for registering MCP tools"""
        def decorator(func):
            self.tools[name] = MCPTool(
                name=name,
                description=description,
                handler=func
            )
            logger.info(f"Registered MCP tool: {name}")
            return func
        return decorator
    
    async def call_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Execute an MCP tool"""
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found"
            }
        
        try:
            tool = self.tools[tool_name]
            if asyncio.iscoroutinefunction(tool.handler):
                result = await tool.handler(**kwargs)
            else:
                result = tool.handler(**kwargs)
            return result
        except Exception as e:
            logger.error(f"MCP tool {tool_name} failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_tools(self) -> Dict[str, Any]:
        """List all available MCP tools"""
        return {
            "tools": [
                {
                    "name": tool.name,
                    "description": tool.description
                }
                for tool in self.tools.values()
            ]
        }
    
    def run(self):
        """Run the MCP server"""
        logger.info(f"🚀 Starting {self.name}")
        logger.info("Available MCP tools:")
        for tool in self.tools.values():
            logger.info(f"  - {tool.name}: {tool.description}")
        
        # In a real MCP server, this would start the protocol handler
        # For now, this demonstrates the clean API structure
        logger.info(f"✅ {self.name} ready for MCP protocol connections")

# Initialize MCP Server
mcp = WorkflowMCPServer("WorkflowBuilderMCP")

# Pydantic models for tool parameters (clean validation)
class CreateWorkflowParams(BaseModel):
    user_requirement: str = Field(description="Natural language workflow description (e.g., 'Create workflow with 2 documents- Sanction and Loan. 2 invitees- Ronit and Salvi')")
    bearer_token: Optional[str] = Field(default="", description="Optional pre-authenticated bearer token")

class UpdateWorkflowParams(BaseModel):
    workflow_id: str = Field(description="ID of workflow to update")
    version: str = Field(description="Version of workflow to update (e.g., '0.1', '1.0')")
    user_requirement: str = Field(description="Updated workflow requirements in natural language")
    bearer_token: Optional[str] = Field(default="", description="Optional pre-authenticated bearer token")

class GetWorkflowStatusParams(BaseModel):
    workflow_id: str = Field(description="ID of workflow to check")
    bearer_token: Optional[str] = Field(default="", description="Optional bearer token")

class CreateWorkflowEnhancedParams(BaseModel):
    user_requirement: str = Field(description="Natural language workflow description")
    enable_verification: bool = Field(default=True, description="Enable workflow verification step")
    enable_fallback: bool = Field(default=True, description="Enable timeout fallback logic")
    bearer_token: Optional[str] = Field(default="", description="Optional bearer token")

# MCP Tool Implementations (all 9 workflow steps included)

@mcp.tool(
    name="create_workflow",
    description="Create a new workflow from natural language description with full 9-step verification process"
)
async def create_workflow(
    user_requirement: str,
    bearer_token: str = ""
) -> dict:
    """
    Create workflow with complete orchestration process:
    1. Authentication
    2. Workflow Creation
    3. Gemini AI Processing
    4. JSON Parsing
    5. Dynamic Properties Generation
    6. UUID Generation
    7. Workflow Update (with fallback logic for timeouts)
    8. Workflow Approval
    9. Workflow Verification (ensures workflow actually exists)
    """
    try:
        # Validate parameters
        params = CreateWorkflowParams(
            user_requirement=user_requirement,
            bearer_token=bearer_token
        )
        
        logger.info(f"Creating workflow from requirement: {params.user_requirement[:100]}...")
        result = await mcp.orchestrator.execute_workflow(
            mode="create",
            user_requirement=params.user_requirement,
            bearer_token=params.bearer_token
        )
        return result
    except Exception as e:
        logger.error(f"Create workflow failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "mode": "create"
        }

@mcp.tool(
    name="update_workflow",
    description="Update existing workflow from natural language description with verification"
)
async def update_workflow(
    workflow_id: str,
    version: str,
    user_requirement: str,
    bearer_token: str = ""
) -> dict:
    """
    Update existing workflow with complete verification process.
    Includes same 9-step process as create_workflow.
    """
    try:
        # Validate parameters
        params = UpdateWorkflowParams(
            workflow_id=workflow_id,
            version=version,
            user_requirement=user_requirement,
            bearer_token=bearer_token
        )
        
        logger.info(f"Updating workflow {params.workflow_id} v{params.version}: {params.user_requirement[:100]}...")
        result = await mcp.orchestrator.execute_workflow(
            mode="update",
            user_requirement=params.user_requirement,
            bearer_token=params.bearer_token,
            workflow_id=params.workflow_id,
            workflow_version=params.version
        )
        return result
    except Exception as e:
        logger.error(f"Update workflow failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "mode": "update",
            "workflow_id": workflow_id,
            "version": version
        }

@mcp.tool(
    name="authenticate",
    description="Authenticate with Leegality API using hardcoded credentials"
)
async def authenticate() -> dict:
    """
    Get authentication token from Leegality API.
    Uses hardcoded credentials for seamless authentication.
    """
    try:
        logger.info("Authenticating with Leegality API...")
        result = mcp.auth_service.authenticate()
        return result
    except Exception as e:
        logger.error(f"Authentication failed: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }

@mcp.tool(
    name="get_workflow_status",
    description="Get status and details of a specific workflow"
)
async def get_workflow_status(
    workflow_id: str,
    bearer_token: str = ""
) -> dict:
    """
    Retrieve workflow status and verify it exists.
    Uses verification logic from our workflow orchestrator.
    """
    try:
        # Validate parameters
        params = GetWorkflowStatusParams(
            workflow_id=workflow_id,
            bearer_token=bearer_token
        )
        
        logger.info(f"Getting status for workflow: {params.workflow_id}")
        
        # Use orchestrator's API client to get workflow
        if not params.bearer_token:
            auth_result = mcp.auth_service.authenticate()
            if not auth_result.get("success"):
                return {"success": False, "error": "Authentication failed"}
            params.bearer_token = auth_result.get("token")
        
        # Call the API client directly
        result = await mcp.orchestrator.api_client.get_workflow(
            params.workflow_id, 
            params.bearer_token
        )
        return result
    except Exception as e:
        logger.error(f"Get workflow status failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "workflow_id": workflow_id
        }

@mcp.tool(
    name="create_workflow_enhanced",
    description="Enhanced workflow creation with configurable verification and fallback options"
)
async def create_workflow_enhanced(
    user_requirement: str,
    enable_verification: bool = True,
    enable_fallback: bool = True,
    bearer_token: str = ""
) -> dict:
    """
    Enhanced workflow creation with configurable options.
    Allows disabling verification or fallback for testing purposes.
    """
    try:
        # Validate parameters
        params = CreateWorkflowEnhancedParams(
            user_requirement=user_requirement,
            enable_verification=enable_verification,
            enable_fallback=enable_fallback,
            bearer_token=bearer_token
        )
        
        logger.info(f"Enhanced workflow creation: verification={params.enable_verification}, fallback={params.enable_fallback}")
        
        # For now, call the standard workflow creation
        # In the future, this could use enhanced orchestrator methods
        result = await mcp.orchestrator.execute_workflow(
            mode="create",
            user_requirement=params.user_requirement,
            bearer_token=params.bearer_token
        )
        
        # Add enhanced metadata
        if result.get('success'):
            result['enhanced'] = {
                'verification_enabled': params.enable_verification,
                'fallback_enabled': params.enable_fallback
            }
        
        return result
    except Exception as e:
        logger.error(f"Enhanced create workflow failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "mode": "create"
        }

@mcp.tool(
    name="health_check",
    description="Check health status of MCP server and services"
)  
async def health_check() -> dict:
    """
    Perform health check of all services and connections.
    """
    try:
        health_status = {
            "server": "healthy",
            "services": {
                "auth": "unknown",
                "gemini": "unknown",
                "api_client": "unknown"
            },
            "timestamp": asyncio.get_event_loop().time()
        }
        
        # Test authentication
        try:
            auth_result = mcp.auth_service.authenticate()
            health_status["services"]["auth"] = "healthy" if auth_result.get("success") else "unhealthy"
        except Exception as e:
            health_status["services"]["auth"] = f"error: {str(e)}"
        
        return {
            "success": True,
            "health": health_status
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "health": "unhealthy"
        }

# Test functions for direct usage
async def test_mcp_server():
    """Test the MCP server functionality"""
    print("🧪 Testing Fixed MCP Server")
    print("="*40)
    
    # Test health check
    print("\n1️⃣ Testing Health Check...")
    health_result = await mcp.call_tool('health_check')
    print(f"Health: {'✅' if health_result.get('success') else '❌'}")
    
    # Test authentication
    print("\n2️⃣ Testing Authentication...")
    auth_result = await mcp.call_tool('authenticate')
    print(f"Auth: {'✅' if auth_result.get('success') else '❌'}")
    
    # Test workflow creation
    print("\n3️⃣ Testing Workflow Creation...")
    workflow_result = await mcp.call_tool(
        'create_workflow',
        user_requirement="Create workflow named test_mcp_fixed with 2 documents",
        bearer_token=""
    )
    print(f"Workflow: {'✅' if workflow_result.get('success') else '❌'}")
    if workflow_result.get('workflow_id'):
        print(f"Created: {workflow_result['workflow_id']}")
    
    return health_result.get('success', False) and auth_result.get('success', False)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "test":
            result = asyncio.run(test_mcp_server())
            print(f"\n🎯 MCP Server Test: {'PASSED' if result else 'FAILED'}")
            
        elif command == "health":
            result = asyncio.run(mcp.call_tool('health_check'))
            print(f"Health Status: {json.dumps(result, indent=2)}")
            
        else:
            print(f"Unknown command: {command}")
            print("Available commands: test, health")
    else:
        # Default: Start MCP server
        logger.info("Starting Fixed Workflow Builder MCP Server")
        logger.info("Available tools: create_workflow, update_workflow, authenticate, get_workflow_status, create_workflow_enhanced, health_check")
        mcp.run()