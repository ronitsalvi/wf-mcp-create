# Leegality Workflow Builder MCP - Claude Integration

A Model Context Protocol (MCP) server for creating Leegality workflows from natural language using Claude AI.

## 🚀 Overview

This project provides a complete workflow creation system that converts natural language requirements into fully functional Leegality e-signature workflows. It uses Claude AI for intelligent JSON generation and follows a robust 8-step orchestration process.

## ✨ Features

- **🤖 Claude AI Integration**: Natural language to structured workflow conversion
- **📋 Complete Workflow Orchestration**: 8-step automated process
- **🔐 Secure Authentication**: Bearer token-based API authentication  
- **📊 Dynamic Properties Generation**: Automated UI configuration
- **🆔 UUID Management**: Automatic ID generation for all workflow elements
- **🔄 API Integration**: Full Leegality platform integration
- **📝 Comprehensive Logging**: Detailed debug and request/response logging
- **🎯 MCP Protocol**: Compatible with Claude Desktop and other MCP clients

## 🏗️ Architecture

### Core Components

- **MCP Server** (`mcp_server.py`): Main MCP protocol implementation
- **CLI Interface** (`cli.py`): Command-line interface for direct usage
- **Claude Service** (`services/gemini_service.py`): AI-powered JSON generation
- **Workflow Orchestrator** (`services/workflow_orchestrator.py`): 8-step process management
- **API Client** (`services/api_client.py`): Leegality platform integration

### 8-Step Workflow Process

1. 🔐 **Authentication** - Validate bearer token
2. 🆕 **Workflow Setup** - Create new workflow container
3. 🤖 **Claude AI Processing** - Generate structured JSON from natural language
4. 📊 **JSON Parsing** - Extract and validate workflow data
5. 🔧 **Dynamic Properties Generation** - Create UI configuration
6. 🆔 **UUID Generation** - Generate unique identifiers
7. 🔄 **Workflow Update** - Upload generated content to platform
8. 🎉 **Workflow Approval** - Publish workflow for use

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Valid Leegality platform bearer token

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/wf-mcp-create.git
cd wf-mcp-create

# Install dependencies
pip install -r requirements.txt
```

### Usage

#### CLI Mode
```bash
# Create a workflow from natural language
python3 cli.py create --token "your-bearer-token" "Create a workflow with 3 documents A, B, C and invitee names Ronit, Sachin for 2 invitees"
```

#### MCP Mode
```bash
# Start MCP server
python3 mcp_server.py
```

## 📝 Example Usage

### Input
```
"Create a workflow with 3 documents- A, B, C and invitee names Ronit, Sachin for 2 invitees"
```

### Output
- ✅ **Workflow Created**: `5f932e0c-9e61-402c-9684-53c9fe93c3f4`
- ✅ **Status**: PUBLISHED
- ✅ **Documents**: A, B, C
- ✅ **Invitees**: Ronit (ronit@example.com), Sachin (sachin@example.com)
- ✅ **Processing Time**: ~3.7 seconds

## 🔧 Configuration

Key configuration options in `config.py`:

```python
# API Configuration
BASE_URL = "https://preprod-gateway.leegality.com"
ENDPOINTS = {
    'WORKFLOW_CREATE': '/workflow-manager/v1/workflow',
    'WORKFLOW_UPDATE': '/workflow-manager/v1/workflow',
    'WORKFLOW_APPROVE': '/workflow-manager/v1/approve'
}

# Claude Configuration
# Direct integration - no external API calls required
```

## 🛠️ Development

### Project Structure
```
├── cli.py                    # Command-line interface
├── mcp_server.py            # MCP server implementation  
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── services/
│   ├── api_client.py        # Leegality API client
│   ├── auth_service.py      # Authentication handling
│   ├── gemini_service.py    # Claude AI integration (renamed from Gemini)
│   ├── workflow_orchestrator.py  # Process orchestration
│   ├── uuid_generator.py    # ID generation utilities
│   └── dynamic_properties_service.py  # UI configuration
└── lib/
    ├── cli_progress.py      # Progress indicators
    └── debug_logger.py      # Logging utilities
```

### Key Features

#### Claude Integration
- **Direct Generation**: No external API calls - Claude generates JSON directly
- **Intelligent Parsing**: Extracts documents, invitees, and workflow requirements
- **Production Format**: Generates Leegality-compatible JSON structure
- **Error Handling**: Robust validation and error recovery

#### Workflow Management
- **Complete Lifecycle**: From creation to publication
- **API Integration**: Full Leegality platform compatibility
- **UUID Management**: Automatic unique identifier generation
- **Dynamic Properties**: Automated UI configuration generation

## 🔒 Security

- **Bearer Token Authentication**: Secure API access
- **No API Keys Storage**: Tokens provided at runtime
- **Request Logging**: Comprehensive audit trail (tokens truncated in logs)
- **Error Handling**: Secure error messages without sensitive data exposure

## 📊 Monitoring & Debugging

- **Request/Response Logging**: All API interactions logged
- **Debug Files**: Detailed JSON logs for troubleshooting
- **Progress Indicators**: Real-time process feedback
- **Error Details**: Comprehensive error reporting

## 🤝 Contributing

This project successfully replaces Gemini AI with Claude for workflow generation while maintaining full compatibility with the existing Leegality platform integration.

### Recent Changes
- ✅ **Claude Integration**: Complete replacement of Gemini API
- ✅ **Email Validation**: Fixed email format requirements
- ✅ **Production Ready**: Successfully tested end-to-end workflow creation
- ✅ **Code Cleanup**: Removed all legacy Gemini API code

## 📄 License

This project is part of the Leegality platform integration suite.

## 🆘 Support

For issues or questions:
1. Check the debug logs in `example-delete-*/` directory
2. Verify bearer token validity
3. Review API response logs for detailed error information

---

**Status**: ✅ Production Ready - Claude Integration Complete
**Last Tested**: Successfully created workflow `5f932e0c-9e61-402c-9684-53c9fe93c3f4` with 3 documents and 2 invitees