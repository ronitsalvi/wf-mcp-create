# Leegality Workflow Creation API Documentation

This document provides comprehensive instructions for creating workflows using Leegality's Workflow Manager API. This documentation is designed to enable Claude AI to seamlessly create workflows in the preprod environment.

## Overview

The Workflow Create API allows you to create new workflows in the Leegality platform. Workflows created through this API start in `DRAFT` status and can later be approved/published using the Workflow Approve API.

## Prerequisites

- **Authentication Required:** You must first authenticate using the OAuth 2.0 Password Grant flow documented in `AUTH.md`
- **Access Token:** A valid Bearer token with `auth *` scope
- **Workflow Template:** A valid workflow template ID

## ✅ Working Workflow Create Flow (Verified)

### 1. Workflow Creation Request

**Endpoint:** `https://preprod-gateway.leegality.com/workflow-manager/v1/workflow`  
**Method:** `POST`  
**Content-Type:** `application/json`

#### Required Headers
```javascript
{
    'accept': 'application/json',
    'Authorization': 'Bearer YOUR_ACCESS_TOKEN',
    'Content-Type': 'application/json'
}
```

#### Request Parameters
```javascript
{
    "name": "string",                    // Workflow name (required)
    "workflowTemplateId": "string",      // Template UUID (required)
    "workflowTemplateVersion": "string", // Template version (required)
    "versionDescription": "string"       // Description (optional)
}
```

#### Complete Workflow Creation Example
```javascript
async function createWorkflow(accessToken, workflowData) {
    const response = await fetch('https://preprod-gateway.leegality.com/workflow-manager/v1/workflow', {
        method: 'POST',
        headers: {
            'accept': 'application/json',
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(workflowData)
    });

    if (response.ok) {
        const result = await response.json();
        return {
            success: true,
            workflowId: result.data.id,
            status: result.data.status,
            data: result.data
        };
    } else {
        const error = await response.text();
        return { success: false, error };
    }
}
```

#### Expected Success Response (201 Created)
```json
{
    "message": "Workflow has been created.",
    "data": {
        "id": "52f42932-5b0e-45da-85de-7408240a6408",
        "name": "Test Ron Claude 1_1",
        "version": "0.1",
        "status": "DRAFT",
        "versionDescription": "Workflow created with correct OAuth flow",
        "createdAt": "2025-07-29T09:16:35.171514166",
        "updatedAt": "2025-07-29T09:16:35.171514166",
        "createdBy": "kavish.saxena@leegality.com",
        "updatedBy": "kavish.saxena@leegality.com",
        "attributeSchemaId": "aad1eecf-906f-4578-83b8-67cac6097513"
    }
}
```

## Claude AI Integration Instructions

### Quick Setup for Claude

When providing this documentation to Claude AI, use this format:

```
I need to create a workflow using Leegality API with the following details:

Authentication: Use AUTH.md for OAuth 2.0 authentication
Workflow Name: "My Test Workflow"
Template ID: "f214c92a-8f67-489a-a4c6-2ef5ae0472c4"
Version: "0.1"
Description: "Created via Claude"

Please follow the WORKFLOW_CREATE.md documentation to create the workflow.
```

### Example Prompts for Claude

#### Basic Workflow Creation
```
Using Leegality authentication from AUTH.md:

Username: kavish.saxena@leegality.com
Password: Test@126

Then create a workflow using WORKFLOW_CREATE.md:
- Name: "Claude Test Workflow"
- Template ID: "f214c92a-8f67-489a-a4c6-2ef5ae0472c4"
- Version: "0.1"
- Description: "Workflow created by Claude AI"
```

#### Complete Workflow Flow
```
Complete workflow creation flow using AUTH.md and WORKFLOW_CREATE.md:

1. Authenticate with username: kavish.saxena@leegality.com, password: Test@126
2. Create workflow: Name "Production Workflow", Template "f214c92a-8f67-489a-a4c6-2ef5ae0472c4"
3. Show me the workflow ID and status
```

## Verified Working Examples

### ✅ Successful Workflow Creation Test
```bash
# First authenticate (see AUTH.md)
curl --location 'https://preprod-gateway.leegality.com/auth/oauth2/token' \
  --header 'accept: application/json' \
  --header 'Authorization: Basic bGVlZ2FsaXR5LWFwcDphZG1pbg==' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --header 'Cookie: _lee=Leegality' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'username=kavish.saxena@leegality.com' \
  --data-urlencode 'password=Test@126' \
  --data-urlencode 'scope=' \
  --data-urlencode 'refresh_token='

# Then create workflow
curl -X 'POST' \
  'https://preprod-gateway.leegality.com/workflow-manager/v1/workflow' \
  -H 'accept: application/json' \
  -H 'Authorization: Bearer [ACCESS_TOKEN]' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Test Ron Claude 1_1",
    "workflowTemplateId": "f214c92a-8f67-489a-a4c6-2ef5ae0472c4",
    "workflowTemplateVersion": "0.1",
    "versionDescription": "Workflow created with correct OAuth flow"
  }'
```

## Configuration

### Environment Variables
```bash
LEEGALITY_API_URL=https://preprod-gateway.leegality.com
LEEGALITY_WORKFLOW_ENDPOINT=/workflow-manager/v1/workflow
```

### Workflow Template Configuration
- **Template ID:** `f214c92a-8f67-489a-a4c6-2ef5ae0472c4` (Verified working)
- **Template Version:** `0.1`
- **Default Status:** `DRAFT`

## Request Validation

### Required Fields
- ✅ `name` - Workflow name (string, max 255 characters)
- ✅ `workflowTemplateId` - Valid UUID format
- ✅ `workflowTemplateVersion` - Version string (e.g., "0.1")

### Optional Fields
- `versionDescription` - Descriptive text for the workflow version

### Field Validation Rules
```javascript
const validateWorkflowData = (data) => {
    const errors = [];
    
    if (!data.name || data.name.trim().length === 0) {
        errors.push('Workflow name is required');
    }
    
    if (!data.workflowTemplateId) {
        errors.push('Workflow template ID is required');
    }
    
    if (!data.workflowTemplateVersion) {
        errors.push('Workflow template version is required');
    }
    
    // UUID format validation
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    if (data.workflowTemplateId && !uuidRegex.test(data.workflowTemplateId)) {
        errors.push('Invalid workflow template ID format');
    }
    
    return errors;
};
```

## Error Handling

### Common Error Responses

#### Authentication Error (401)
```json
{
    "error": "Unauthorized",
    "message": "Authentication failed", 
    "status": 401,
    "timestamp": "1753781187164"
}
```

#### Invalid Template (400)
```json
{
    "error": "Bad Request",
    "message": "Invalid workflow template ID",
    "status": 400
}
```

#### Missing Required Fields (400)
```json
{
    "error": "Bad Request",
    "message": "Workflow name is required",
    "status": 400
}
```

### Error Handling Example
```javascript
async function handleWorkflowResponse(response) {
    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        
        switch (response.status) {
            case 401:
                throw new Error('Authentication failed. Please re-authenticate.');
            case 400:
                throw new Error(`Invalid request: ${error.message || 'Bad request'}`);
            case 404:
                throw new Error('Workflow template not found');
            case 403:
                throw new Error('Access denied. Check your permissions.');
            default:
                throw new Error(`Workflow creation failed: ${response.status}`);
        }
    }
    return await response.json();
}
```

## Security Best Practices

### 1. Token Management
- ✅ Always use fresh access tokens
- ✅ Check token expiry before requests
- ✅ Handle token refresh gracefully
- ✅ Never log access tokens

### 2. Input Validation
- ✅ Validate workflow names for special characters
- ✅ Verify template ID format
- ✅ Sanitize description fields
- ✅ Check field length limits

### 3. Production Considerations
- ⚠️ **Important:** These examples are for preprod environment only
- 🔒 Production will require different endpoints and templates
- 🔐 Implement proper error logging without sensitive data
- 📝 Monitor API usage and rate limits

## Complete Integration Example

### Full Workflow Creation Class
```javascript
class LeegalityWorkflowManager {
    constructor(authClient) {
        this.authClient = authClient;
        this.baseUrl = 'https://preprod-gateway.leegality.com';
        this.workflowEndpoint = '/workflow-manager/v1/workflow';
    }

    async createWorkflow(workflowData) {
        // Validate input
        const errors = this.validateWorkflowData(workflowData);
        if (errors.length > 0) {
            throw new Error(`Validation failed: ${errors.join(', ')}`);
        }

        // Ensure authentication
        await this.authClient.ensureAuthenticated();

        // Make request
        const response = await fetch(`${this.baseUrl}${this.workflowEndpoint}`, {
            method: 'POST',
            headers: {
                'accept': 'application/json',
                'Authorization': `Bearer ${this.authClient.getAccessToken()}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(workflowData)
        });

        if (response.ok) {
            const result = await response.json();
            return {
                success: true,
                workflowId: result.data.id,
                status: result.data.status,
                message: result.message,
                data: result.data
            };
        } else {
            return await this.handleError(response);
        }
    }

    validateWorkflowData(data) {
        const errors = [];
        
        if (!data.name?.trim()) errors.push('Workflow name is required');
        if (!data.workflowTemplateId) errors.push('Template ID is required');
        if (!data.workflowTemplateVersion) errors.push('Template version is required');
        
        return errors;
    }

    async handleError(response) {
        const error = await response.json().catch(() => ({}));
        return {
            success: false,
            status: response.status,
            error: error.message || response.statusText
        };
    }
}
```

## Usage Examples

### Basic Usage
```javascript
// Initialize with authentication
const auth = new LeegalityAuth('username', 'password');
const workflowManager = new LeegalityWorkflowManager(auth);

// Create workflow
const result = await workflowManager.createWorkflow({
    name: "My New Workflow",
    workflowTemplateId: "f214c92a-8f67-489a-a4c6-2ef5ae0472c4",
    workflowTemplateVersion: "0.1",
    versionDescription: "Created via API"
});

if (result.success) {
    console.log('Workflow created:', result.workflowId);
    console.log('Status:', result.status); // DRAFT
} else {
    console.error('Creation failed:', result.error);
}
```

### Batch Workflow Creation
```javascript
async function createMultipleWorkflows(workflowDefinitions) {
    const results = [];
    
    for (const workflow of workflowDefinitions) {
        try {
            const result = await workflowManager.createWorkflow(workflow);
            results.push({ ...result, name: workflow.name });
        } catch (error) {
            results.push({ 
                success: false, 
                name: workflow.name, 
                error: error.message 
            });
        }
        
        // Add delay to respect rate limits
        await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    return results;
}
```

## Testing and Validation

### Test Workflow Template
- **Template ID:** `f214c92a-8f67-489a-a4c6-2ef5ae0472c4`
- **Version:** `0.1`
- **Status:** ✅ Verified Working

### Validation Checklist
- [ ] Authentication returns valid Bearer token
- [ ] Workflow name is provided and valid
- [ ] Template ID exists and is accessible
- [ ] Request returns 201 Created
- [ ] Response includes workflow ID
- [ ] Workflow status is DRAFT
- [ ] Created/Updated timestamps are present

### Test Data Examples
```javascript
// Valid test data
const validWorkflow = {
    name: "Test Workflow " + Date.now(),
    workflowTemplateId: "f214c92a-8f67-489a-a4c6-2ef5ae0472c4",
    workflowTemplateVersion: "0.1",
    versionDescription: "Test workflow for validation"
};

// Invalid test cases
const invalidWorkflows = [
    { /* missing name */ },
    { name: "", workflowTemplateId: "invalid-id" },
    { name: "Test", workflowTemplateId: "00000000-0000-0000-0000-000000000000" }
];
```

## Troubleshooting

### Common Issues

#### 1. Authentication Failures
- **Symptom:** 401 Unauthorized
- **Solution:** Re-authenticate using AUTH.md flow
- **Check:** Token expiry, Bearer format

#### 2. Template Not Found
- **Symptom:** 404 or template-related errors
- **Solution:** Verify template ID is correct
- **Check:** Template exists and is accessible

#### 3. Validation Errors
- **Symptom:** 400 Bad Request
- **Solution:** Check required fields and formats
- **Check:** Name, template ID, version format

### Debug Steps
1. Verify authentication token is valid
2. Check all required fields are present
3. Validate template ID format (UUID)
4. Test with known working template
5. Check API endpoint URL

### Common Solutions
- Use exact template ID: `f214c92a-8f67-489a-a4c6-2ef5ae0472c4`
- Ensure Bearer token format: `Bearer {token}`
- Include all required headers
- Use JSON content-type for request body

## Integration with Other APIs

### Workflow Lifecycle
1. **Create** (this API) → Status: `DRAFT`
2. **Approve** (WORKFLOW_APPROVE.md) → Status: `PUBLISHED`
3. **Execute** → Workflow runs

### Next Steps After Creation
```javascript
// After successful creation
if (createResult.success) {
    console.log(`Workflow created: ${createResult.workflowId}`);
    
    // Next: Approve the workflow (see WORKFLOW_APPROVE.md)
    const approveResult = await approveWorkflow(
        createResult.workflowId, 
        createResult.data.version
    );
}
```

## Version History
- **v1.0** - Initial workflow creation API documentation (Working)

---
*Last updated: January 2025*  
*Status: ✅ Verified Working*  
*Related: AUTH.md, WORKFLOW_APPROVE.md*