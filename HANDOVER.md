# MCP Workflow Builder - Production Ready System

A complete MCP (Model Context Protocol) server that creates document signing workflows using natural language prompts. Built with Python and Gemini AI integration.

## 🚀 Quick Deployment

### Prerequisites
- Python 3.8+ installed
- Terminal/command line access  

### 1. Install Dependencies
```bash
cd workflow-nlp-python
pip install -r requirements.txt
```

### 2. Start the MCP Server
```bash
python3 mcp_server.py
```

### 3. Test Workflow Creation
```bash
# Quick test with your custom prompt
python3 -c "
import asyncio, sys
sys.path.insert(0, '.')
from mcp_server import mcp
asyncio.run(mcp.call_tool('create_workflow', user_requirement='Create a workflow with 3 documents named A, B and C. 2 Invitees with name- John and Mary.'))
"
```

---

## 💻 CLI Interface

### 🚀 Quick CLI Usage

The system now includes a terminal CLI interface for easy command-line workflow processing:

```bash
# Install CLI dependencies
pip install click rich

# Make CLI executable
chmod +x cli.py

# Create workflow from command line
python3 cli.py create "Create a workflow with 3 documents named A, B and C. 2 Invitees with name- John and Mary."

# Update existing workflow  
python3 cli.py update <workflow-id> <version> "Updated workflow description"

# Interactive mode
python3 cli.py --interactive
```

### 📋 Available CLI Commands

| Command | Description | Usage |
|---------|-------------|-------|
| **create** | Create new workflow from natural language | `python3 cli.py create "your prompt"` |
| **update** | Update existing workflow | `python3 cli.py update <id> <version> "prompt"` |
| **--interactive** | Start interactive mode | `python3 cli.py -i` |
| **--help** | Show help information | `python3 cli.py --help` |
| **--json** | JSON output format | `python3 cli.py create "prompt" --json` |
| **--verbose** | Enable verbose output | `python3 cli.py create "prompt" -v` |

### 🎯 CLI Examples

**Basic workflow creation:**
```bash
python3 cli.py create "Create a workflow with 2 documents and 2 invitees"
```

**Complex workflow:**
```bash
python3 cli.py create "I need a workflow for loan documentation with 4 documents: Application, Credit Check, Approval Letter, and Terms. 3 signers: Applicant, Loan Officer, Bank Manager"
```

**With your specific requirements:**
```bash
python3 cli.py create "3 documents- X, Y, Z and 2 invitees with name- A and B. Invitee email should be a@lee.com and b@lee.com."
```

**Interactive mode (recommended for beginners):**
```bash
python3 cli.py --interactive
# Follow the prompts for guided workflow creation
```

**JSON output for automation:**
```bash
python3 cli.py create "your prompt" --json > result.json
```

### 🖥️ CLI Features

- **Real-time progress:** 8-step visual progress with emojis and colors
- **Interactive mode:** Guided workflow creation with prompts
- **Error handling:** Clear error messages and help
- **JSON output:** Machine-readable results for automation
- **Verbose mode:** Detailed execution information
- **Same backend:** Uses identical workflow logic as MCP server

---

## 📋 System Architecture Explainer

### 🎯 Complete 8-Step Workflow Journey

The system executes a complete workflow creation process from natural language to a published workflow:

**Step 1: 🔐 Authentication** → **Step 2: 🆕 Workflow Setup** → **Step 3: 🤖 Gemini Processing** → **Step 4: 📊 JSON Parsing** → **Step 5: 🔧 Dynamic Properties** → **Step 6: 🆔 UUID Generation** → **Step 7: 🔄 Workflow Update** → **Step 8: 🎉 Workflow Approval**

### 📁 Core Files Explained

#### **Main Server**
- **`mcp_server.py`** - Main MCP server with 6 workflow tools
  - Uses FastMCP framework for tool registration
  - Handles: create_workflow, update_workflow, authenticate, get_workflow_status, health_check
  - **Entry Point:** All workflow requests start here

#### **Configuration**
- **`config.py`** - All hardcoded settings and credentials
  - **Gemini AI:** API key, model (gemini-2.5-flash), base URL
  - **Leegality API:** Authentication credentials, endpoints, payloads
  - **Workflow Template:** Hardcoded template ID and version
  - **⚙️ No external configuration needed**

#### **Service Layer**
- **`services/workflow_orchestrator.py`** - **CORE ORCHESTRATOR**
  - **Main Journey:** Executes complete 8-step process
  - **Entry Method:** `execute_workflow(mode, user_requirement, bearer_token)`
  - **Coordinates:** All service calls in correct sequence
  - **Progress Tracking:** Logs each step execution

- **`services/auth_service.py`** - Leegality API authentication
  - **Method:** `authenticate()` → returns bearer token
  - **Credentials:** Uses hardcoded username/password from config
  - **Step 1 Handler:** Called at workflow start

- **`services/gemini_service.py`** - **AI PROCESSING ENGINE**
  - **Key Method:** `process_natural_language(user_requirement)`
  - **Prompt Location:** `_build_comprehensive_prompt()` method (lines 106-211)
  - **💡 TO IMPROVE GEMINI RESULTS:** Edit this file, method `_build_comprehensive_prompt()`
  - **Model Used:** Gemini 2.5-flash with temperature 0.1
  - **Returns:** Structured JSON with documents and invitees

- **`services/api_client.py`** - Leegality API HTTP client
  - **Methods:** create_workflow(), update_workflow(), approve_workflow()
  - **Handles:** All HTTP communication with Leegality backend
  - **Error Handling:** 409 conflicts, timeouts, retries

- **`services/uuid_generator.py`** - UUID generation with placeholder preservation
  - **Method:** `generate_uuids_for_payload()` 
  - **Preserves:** Generic placeholder IDs from Gemini
  - **Generates:** Real UUIDs for workflow entities

- **`services/dynamic_properties_service.py`** - UI properties enhancement
  - **Method:** `generate_complete_dynamic_properties()`
  - **Fallback Logic:** No external algorithm dependency
  - **Enhances:** Minimal dynamic properties from Gemini

#### **Dependencies**
- **`requirements.txt`** - Python package dependencies
  - **Core:** mcp, fastmcp, requests, pydantic, asyncio-pool, structlog

---

## 🤖 Gemini AI Prompt System

### 📝 Where Prompts Are Stored

**File:** `services/gemini_service.py`  
**Method:** `_build_comprehensive_prompt(user_requirement)` (lines 106-211)

### 🔧 How to Improve Gemini Results

**To modify AI behavior, edit this file:**
```python
# In services/gemini_service.py, method _build_comprehensive_prompt()

def _build_comprehensive_prompt(self, user_requirement: str) -> str:
    return f"""You are a workflow generation AI that creates minimal JSON structures for document signing workflows.

IMPORTANT: Generate ONLY valid JSON in your response. No markdown blocks, no explanations, no additional text.

User Requirement: "{user_requirement}"

ANALYZE the requirement and extract:
- Number of documents needed
- Document names (or create generic names)
- Number of invitees/signers needed  
- Invitee names (or create generic names)

GENERATE JSON with this EXACT minimal structure:
...
"""
```

**Key Areas to Modify:**
1. **Instructions (lines 108-120):** Change AI behavior and output requirements
2. **JSON Structure (lines 122-200):** Modify required workflow schema
3. **Rules (lines 202-211):** Add/modify validation rules

### 📊 Prompt Flow

1. **User Input:** `"Create workflow with 3 documents named A, B, C..."`
2. **Prompt Building:** `_build_comprehensive_prompt()` wraps user input with instructions
3. **AI Processing:** Sent to Gemini 2.5-flash with temperature 0.1
4. **Response Parsing:** `_parse_gemini_response()` extracts JSON from AI output
5. **Validation:** Checks for required fields (dynamicProperties, workflowData)

---

## 🛠️ Available MCP Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| **create_workflow** | Main workflow creation from natural language | `user_requirement`, `bearer_token?` |
| **update_workflow** | Update existing workflow | `user_requirement`, `workflow_id`, `workflow_version?`, `bearer_token?` |
| **authenticate** | Get Leegality bearer token | None |
| **get_workflow_status** | Check workflow details | `workflow_id`, `bearer_token?` |
| **health_check** | System diagnostics | None |

---

## 📋 Testing Scenarios

### Test Your Own Prompts
```bash
# Replace with your custom requirement
python3 -c "
import asyncio, sys
sys.path.insert(0, '.')
from mcp_server import mcp
asyncio.run(mcp.call_tool('create_workflow', user_requirement='YOUR_CUSTOM_PROMPT_HERE'))
"
```

### Successful Test Cases
**Basic Workflow:**
```
Create a workflow with 2 documents and 2 invitees
```

**Complex Workflow:**
```
I need a workflow for loan documentation with 4 documents: Application, Credit Check, Approval Letter, and Terms. 3 signers: Applicant, Loan Officer, Bank Manager
```

**Specific Names:**
```
3 documents- X, Y, Z and 2 invitees with name- A and B. Invitee email should be a@lee.com and b@lee.com.
```

---

## 🔧 System Configuration

### Hardcoded Settings (config.py)
- **Gemini API Key:** AIzaSyDlwtCyXrlhQzMCAvK8QEEbh46D2AFf-xc
- **Leegality Username:** kavish.saxena@leegality.com  
- **Environment:** Preprod gateway
- **Workflow Template:** f214c92a-8f67-489a-a4c6-2ef5ae0472c4
- **Timeout:** 120 seconds

### No External Configuration Required
All credentials and settings are hardcoded for immediate deployment.

---

## ⚡ Performance & Features

- **8-Step Workflow:** Complete end-to-end process
- **Gemini 2.5-Flash:** Latest AI model for better accuracy
- **Error Handling:** Comprehensive fallback logic
- **UUID Generation:** Preserves placeholder relationships
- **Generic Processing:** No template dependencies
- **Self-Contained:** All dependencies included

---

## 🎯 Expected Results

**Successful Workflow Creation:**
```json
{
  "success": true,
  "workflow_id": "uuid-string",
  "workflow_version": "0.1", 
  "status": "PUBLISHED",
  "message": "Workflow create completed successfully!"
}
```

**The system is ready for production deployment!** 🚀

All workflows are created, updated, and published automatically from natural language descriptions.