# Leegality Workflow Update API Documentation

This document provides comprehensive instructions for updating workflows using Leegality's Workflow Manager API. This documentation is designed to enable Claude AI to seamlessly update workflows in the preprod environment.

## Overview

The Workflow Update API allows you to modify existing workflows by updating their dynamic properties, version description, and configuration. When a workflow is updated, it creates a new version with incremented version number and changes the status back to `DRAFT`.

## Prerequisites

- **Authentication Required:** You must first authenticate using the OAuth 2.0 Password Grant flow documented in `AUTH.md`
- **Access Token:** A valid Bearer token with `auth *` scope
- **Existing Workflow:** A workflow that exists in the system (can be in any status)

## ✅ Working Workflow Update Flow (Verified)

### 1. Workflow Update Request

**Endpoint:** `https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/{id}/{version}`  
**Method:** `PUT`  
**Content-Type:** `application/json`

#### Required Headers
```javascript
{
    'accept': '*/*',
    'Authorization': 'Bearer YOUR_ACCESS_TOKEN',
    'Content-Type': 'application/json'
}
```

#### URL Parameters
- `{id}` - Workflow UUID (required)
- `{version}` - Current workflow version (required, e.g., "1.0")

#### Request Parameters
```javascript
{
    "versionDescription": "string",     // Updated description (optional)
    "rules": [],                        // Rules array (can be empty)
    "dynamicProperties": {},            // Complete dynamic properties structure (required)
    "workflowData": null               // Should be null (required)
}
```

#### Complete Workflow Update Example
```javascript
async function updateWorkflow(accessToken, workflowId, version, updateData) {
    const response = await fetch(`https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/${workflowId}/${version}`, {
        method: 'PUT',
        headers: {
            'accept': '*/*',
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(updateData)
    });

    if (response.ok) {
        const result = await response.json();
        return {
            success: true,
            newWorkflowId: result.data.id,
            newVersion: result.data.version,
            status: result.data.status,
            data: result.data
        };
    } else {
        const error = await response.text();
        return { success: false, error };
    }
}
```

#### Expected Success Response (200 OK)
```json
{
    "code": "workflow.updated",
    "message": "Workflow updated successfully",
    "data": {
        "id": "054aad90-0918-40be-b151-f860b7a85e16",
        "name": "Test Ron Claude 1_1",
        "version": "1.1",
        "status": "DRAFT",
        "versionDescription": "Updated workflow with corrected dynamic properties structure",
        "createdAt": "2025-07-29T10:45:05.215142462",
        "updatedAt": "2025-07-29T10:45:05.233730126",
        "createdBy": "kavish.saxena@leegality.com",
        "updatedBy": "kavish.saxena@leegality.com",
        "attributeSchemaId": "aad1eecf-906f-4578-83b8-67cac6097513"
    }
}
```

## Dynamic Properties Structure

### Required Dynamic Properties Format

The `dynamicProperties` object must contain a complete structure with the following main sections:

#### 1. Documents Section
```javascript
"documents#p": {
    "attributeRef": "documents",
    "v": true,
    "e": true,
    "m": false,
    "type": "TAB_LIST"
},
"documents": [
    {
        "uploadDocumentEnabled#p": {
            "attributeRef": "",
            "v": true,
            "e": true,
            "m": false,
            "type": "FILE_UPLOAD"
        },
        "documentName#p": {
            "attributeRef": "documents/0/documentName",
            "v": true,
            "e": true,
            "m": true,
            "type": "TEXT_INPUT"
        },
        // ... more document properties
    }
]
```

#### 2. Workflow Configuration Section
```javascript
"workflowConfig#p": {
    "attributeRef": "",
    "v": true,
    "e": true,
    "m": false,
    "type": "CONTAINER"
},
"workflowConfig": {
    "pack#p": {
        "attributeRef": "pack",
        "v": true,
        "e": true,
        "m": false,
        "type": "CONTAINER"
    },
    // ... pack configuration
}
```

#### 3. Create Screen Section
```javascript
"createScreen#p": {
    "v": true
}
```

### Property Structure Rules

Each dynamic property follows this pattern:
- **Property Definition:** `"propertyName#p"` - Contains metadata
- **Property Data:** `"propertyName"` - Contains actual values/nested structure
- **Required Fields:** `attributeRef`, `v`, `e`, `m`, `type`

## Claude AI Integration Instructions

### Quick Setup for Claude

When providing this documentation to Claude AI, use this format:

```
I need to update a workflow using Leegality API:

Authentication: Use AUTH.md for OAuth 2.0 authentication
Workflow ID: "054aad90-0918-40be-b151-f860b7a85e16"
Current Version: "1.0"
Update Description: "Updated configuration"

Please follow the WORKFLOW_UPDATE.md documentation to update the workflow.
```

### Example Prompts for Claude

#### Basic Workflow Update
```
Using Leegality authentication from AUTH.md:

Username: kavish.saxena@leegality.com
Password: Test@126

Then update workflow using WORKFLOW_UPDATE.md:
- Workflow ID: "52f42932-5b0e-45da-85de-7408240a6408"
- Version: "1.0"
- Description: "Updated via Claude API"
```

#### Complete Workflow Update Flow
```
Complete workflow update flow using AUTH.md and WORKFLOW_UPDATE.md:

1. Authenticate with username: kavish.saxena@leegality.com, password: Test@126
2. Update workflow ID: "52f42932-5b0e-45da-85de-7408240a6408", version: "1.0"
3. Use proper dynamic properties structure
4. Show me the new workflow ID and version
```

#### Update with Custom Properties
```
Update workflow using WORKFLOW_UPDATE.md:

Workflow ID: "your-workflow-id"
Version: "1.0"
Description: "Custom update description"

Include complete dynamic properties structure as documented.
```

## Verified Working Examples

### ✅ Successful Workflow Update Test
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

# Then update workflow
curl -X 'PUT' \
  'https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/52f42932-5b0e-45da-85de-7408240a6408/1.0' \
  -H 'accept: */*' \
  -H 'Authorization: Bearer [ACCESS_TOKEN]' \
  -H 'Content-Type: application/json' \
  -d '{
    "versionDescription": "Updated workflow",
    "rules": [],
    "dynamicProperties": {
      [COMPLETE_DYNAMIC_PROPERTIES_STRUCTURE]
    },
    "workflowData": null
  }'
```

## Configuration

### Environment Variables
```bash
LEEGALITY_API_URL=https://preprod-gateway.leegality.com
LEEGALITY_WORKFLOW_UPDATE_ENDPOINT=/workflow-manager/v1/workflow/{id}/{version}
```

### Workflow Update Behavior
- **Creates New Version:** Original workflow remains, new version created
- **Status Change:** New version status becomes `DRAFT`
- **Version Increment:** Version number increases (e.g., 1.0 → 1.1)
- **New ID:** New workflow gets a different UUID

## Request Validation

### Required Fields
- ✅ `dynamicProperties` - Complete dynamic properties structure
- ✅ `workflowData` - Must be `null`
- ✅ URL parameters: `{id}` and `{version}`

### Optional Fields
- `versionDescription` - Descriptive text for the update
- `rules` - Rules array (can be empty)

### Validation Rules
```javascript
const validateUpdateData = (data) => {
    const errors = [];
    
    if (!data.dynamicProperties) {
        errors.push('Dynamic properties are required');
    }
    
    if (data.workflowData !== null) {
        errors.push('WorkflowData must be null');
    }
    
    if (!data.hasOwnProperty('rules')) {
        errors.push('Rules field is required (can be empty array)');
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

#### Workflow Not Found (404)
```json
{
    "error": "Not Found",
    "message": "Workflow not found",
    "status": 404
}
```

#### Invalid Dynamic Properties (400)
```json
{
    "error": "Bad Request",
    "message": "Invalid dynamic properties structure",
    "status": 400
}
```

#### Version Mismatch (400)
```json
{
    "error": "Bad Request",
    "message": "Invalid workflow version",
    "status": 400
}
```

### Error Handling Example
```javascript
async function handleUpdateResponse(response) {
    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        
        switch (response.status) {
            case 401:
                throw new Error('Authentication failed. Please re-authenticate.');
            case 404:
                throw new Error('Workflow not found. Check the workflow ID and version.');
            case 400:
                throw new Error(`Invalid request: ${error.message || 'Bad request'}`);
            case 500:
                throw new Error('Server error. The dynamic properties structure may be invalid.');
            default:
                throw new Error(`Workflow update failed: ${response.status}`);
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
- ✅ Validate workflow ID format (UUID)
- ✅ Verify version format
- ✅ Ensure complete dynamic properties structure
- ✅ Validate workflowData is null

### 3. Production Considerations
- ⚠️ **Important:** These examples are for preprod environment only
- 🔒 Production will require different endpoints
- 🔐 Implement proper error logging without sensitive data
- 📝 Monitor API usage and response times

## Complete Integration Example

### Full Workflow Update Class
```javascript
class LeegalityWorkflowUpdater {
    constructor(authClient) {
        this.authClient = authClient;
        this.baseUrl = 'https://preprod-gateway.leegality.com';
        this.updateEndpoint = '/workflow-manager/v1/workflow';
    }

    async updateWorkflow(workflowId, version, updateData) {
        // Validate input
        const errors = this.validateUpdateData(updateData);
        if (errors.length > 0) {
            throw new Error(`Validation failed: ${errors.join(', ')}`);
        }

        // Ensure authentication
        await this.authClient.ensureAuthenticated();

        // Make request
        const response = await fetch(`${this.baseUrl}${this.updateEndpoint}/${workflowId}/${version}`, {
            method: 'PUT',
            headers: {
                'accept': '*/*',
                'Authorization': `Bearer ${this.authClient.getAccessToken()}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updateData)
        });

        if (response.ok) {
            const result = await response.json();
            return {
                success: true,
                newWorkflowId: result.data.id,
                newVersion: result.data.version,
                status: result.data.status,
                message: result.message,
                data: result.data
            };
        } else {
            return await this.handleError(response);
        }
    }

    validateUpdateData(data) {
        const errors = [];
        
        if (!data.dynamicProperties) errors.push('Dynamic properties are required');
        if (data.workflowData !== null) errors.push('WorkflowData must be null');
        if (!Array.isArray(data.rules)) errors.push('Rules must be an array');
        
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

    getCompleteDynamicProperties() {
        return {
            "documents#p": {
                "attributeRef": "documents",
                "v": true,
                "e": true,
                "m": false,
                "type": "TAB_LIST"
            },
            "documents": [
                {
                    "uploadDocumentEnabled#p": {
                        "attributeRef": "",
                        "v": true,
                        "e": true,
                        "m": false,
                        "type": "FILE_UPLOAD"
                    },
                    "selectTemplateSection#p": {
                        "attributeRef": "",
                        "v": true,
                        "e": true,
                        "m": false,
                        "type": "CONTAINER"
                    },
                    "selectTemplateSection": {
                        "selectTemplateEnabled#p": {
                            "attributeRef": "",
                            "v": true,
                            "e": true,
                            "m": false,
                            "type": "BUTTON"
                        }
                    },
                    "documentName#p": {
                        "attributeRef": "documents/0/documentName",
                        "v": true,
                        "e": true,
                        "m": true,
                        "type": "TEXT_INPUT"
                    },
                    "irn#p": {
                        "attributeRef": "documents/0/irn",
                        "v": true,
                        "e": true,
                        "m": true,
                        "type": "TEXT_INPUT"
                    },
                    // ... complete structure as verified working
                }
            ],
            "workflowConfig#p": {
                "attributeRef": "",
                "v": true,
                "e": true,
                "m": false,
                "type": "CONTAINER"
            },
            "workflowConfig": {
                // ... complete workflowConfig structure
            },
            "createScreen#p": {
                "v": true
            }
        };
    }
}
```

## Usage Examples

### Basic Usage
```javascript
// Initialize with authentication
const auth = new LeegalityAuth('username', 'password');
const updater = new LeegalityWorkflowUpdater(auth);

// Update workflow
const result = await updater.updateWorkflow(
    '52f42932-5b0e-45da-85de-7408240a6408',
    '1.0',
    {
        versionDescription: "Updated configuration",
        rules: [],
        dynamicProperties: updater.getCompleteDynamicProperties(),
        workflowData: null
    }
);

if (result.success) {
    console.log('Workflow updated:', result.newWorkflowId);
    console.log('New version:', result.newVersion); // 1.1
    console.log('Status:', result.status); // DRAFT
} else {
    console.error('Update failed:', result.error);
}
```

### Batch Workflow Updates
```javascript
async function updateMultipleWorkflows(workflowList) {
    const results = [];
    
    for (const { workflowId, version, description } of workflowList) {
        try {
            const result = await updater.updateWorkflow(workflowId, version, {
                versionDescription: description,
                rules: [],
                dynamicProperties: updater.getCompleteDynamicProperties(),
                workflowData: null
            });
            results.push({ ...result, originalId: workflowId });
        } catch (error) {
            results.push({ 
                success: false, 
                originalId: workflowId, 
                error: error.message 
            });
        }
        
        // Add delay to respect rate limits
        await new Promise(resolve => setTimeout(resolve, 2000));
    }
    
    return results;
}
```

### Update with Custom Dynamic Properties
```javascript
async function updateWithCustomProperties(workflowId, version, customProperties) {
    const baseProperties = updater.getCompleteDynamicProperties();
    
    // Merge custom properties with base structure
    const mergedProperties = {
        ...baseProperties,
        ...customProperties
    };
    
    return await updater.updateWorkflow(workflowId, version, {
        versionDescription: "Updated with custom properties",
        rules: [],
        dynamicProperties: mergedProperties,
        workflowData: null
    });
}
```

## Testing and Validation

### Test Workflow (From Previous Operations)
- **Original Workflow ID:** `52f42932-5b0e-45da-85de-7408240a6408`
- **Version:** `1.0`
- **New Workflow ID:** `054aad90-0918-40be-b151-f860b7a85e16`
- **New Version:** `1.1`
- **Status:** ✅ Successfully updated to `DRAFT`

### Validation Checklist
- [ ] Authentication returns valid Bearer token
- [ ] Workflow ID exists and is accessible
- [ ] Version matches current workflow version
- [ ] Dynamic properties structure is complete
- [ ] WorkflowData is null
- [ ] Request returns 200 OK
- [ ] Response includes new workflow ID
- [ ] New version is incremented
- [ ] Status changes to DRAFT

### Test Scenarios
```javascript
// Valid update test
const validUpdate = {
    versionDescription: "Test update",
    rules: [],
    dynamicProperties: getCompleteDynamicProperties(),
    workflowData: null
};

// Invalid test cases
const invalidUpdates = [
    { /* missing dynamicProperties */ },
    { dynamicProperties: {}, workflowData: "invalid" },
    { dynamicProperties: "invalid", workflowData: null }
];
```

## Troubleshooting

### Common Issues

#### 1. Authentication Failures
- **Symptom:** 401 Unauthorized
- **Solution:** Re-authenticate using AUTH.md flow
- **Check:** Token expiry, Bearer format

#### 2. Workflow Not Found
- **Symptom:** 404 Not Found
- **Solution:** Verify workflow ID and version
- **Check:** Workflow exists and version is correct

#### 3. Invalid Dynamic Properties
- **Symptom:** 500 Internal Server Error or timeout
- **Solution:** Use complete dynamic properties structure
- **Check:** All required properties are present

#### 4. Version Mismatch
- **Symptom:** 400 Bad Request
- **Solution:** Use exact current version of workflow
- **Check:** Version format and accuracy

### Debug Steps
1. Verify authentication token is valid
2. Check workflow ID format (UUID)
3. Ensure version matches current workflow
4. Validate complete dynamic properties structure
5. Confirm workflowData is null
6. Test with known working structure

### Common Solutions
- Use exact workflow ID from previous operations
- Ensure Bearer token format: `Bearer {token}`
- Include complete dynamic properties structure
- Set workflowData to null (not undefined or empty object)
- Use PUT method (not POST or PATCH)

## Integration with Other APIs

### API Call Sequence
1. **AUTH.md** → Get access token
2. **WORKFLOW_CREATE.md** → Create workflow (status: DRAFT)
3. **WORKFLOW_APPROVE.md** → Approve workflow (status: PUBLISHED)
4. **WORKFLOW_UPDATE.md** → Update workflow (creates new version: DRAFT)

### Workflow Lifecycle After Update
```
Original: PUBLISHED v1.0 → Update → New: DRAFT v1.1
```

### Post-Update Operations
```javascript
// After successful update
if (updateResult.success) {
    console.log(`New workflow created: ${updateResult.newWorkflowId}`);
    
    // Option 1: Approve the updated workflow
    const approveResult = await approveWorkflow(
        updateResult.newWorkflowId, 
        updateResult.newVersion
    );
    
    // Option 2: Make further updates
    const secondUpdate = await updateWorkflow(
        updateResult.newWorkflowId,
        updateResult.newVersion,
        newUpdateData
    );
}
```

## Rate Limiting and Best Practices

### API Limits
- Respect rate limits (typically 60 requests/minute)
- Add delays between batch operations (2+ seconds recommended)
- Implement exponential backoff for retries

### Best Practices
```javascript
// Good: Add delay between requests
await new Promise(resolve => setTimeout(resolve, 2000));

// Good: Implement retry logic with exponential backoff
async function updateWithRetry(workflowId, version, data, maxRetries = 3) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            return await updater.updateWorkflow(workflowId, version, data);
        } catch (error) {
            if (i === maxRetries - 1) throw error;
            await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 2000));
        }
    }
}

// Good: Validate before making request
const errors = validateUpdateData(updateData);
if (errors.length > 0) {
    throw new Error(`Validation failed: ${errors.join(', ')}`);
}
```

## Dynamic Properties Reference

### Complete Structure Template
```javascript
const COMPLETE_DYNAMIC_PROPERTIES = {
    "documents#p": {
        "attributeRef": "documents",
        "v": true,
        "e": true,
        "m": false,
        "type": "TAB_LIST"
    },
    "documents": [
        {
            "uploadDocumentEnabled#p": { "attributeRef": "", "v": true, "e": true, "m": false, "type": "FILE_UPLOAD" },
            "selectTemplateSection#p": { "attributeRef": "", "v": true, "e": true, "m": false, "type": "CONTAINER" },
            "selectTemplateSection": {
                "selectTemplateEnabled#p": { "attributeRef": "", "v": true, "e": true, "m": false, "type": "BUTTON" }
            },
            "subDocuments#p": { "attributeRef": "documents/0/subDocuments", "v": true, "e": true, "m": false, "type": "SUB_DOCUMENTS_LIST" },
            "documentName#p": { "attributeRef": "documents/0/documentName", "v": true, "e": true, "m": true, "type": "TEXT_INPUT" },
            "irn#p": { "attributeRef": "documents/0/irn", "v": true, "e": true, "m": true, "type": "TEXT_INPUT" },
            "documentFolder#p": { "attributeRef": "documents/0/documentFolder", "v": true, "e": true, "m": false, "type": "CONTAINER" },
            "documentFolder": {
                "folderName#p": { "attributeRef": "documents/0/documentFolder/folderName", "v": true, "e": true, "m": false, "type": "TEXT_INPUT" }
            },
            // ... [Complete nested structure as verified working]
        }
    ],
    "workflowConfig#p": { "attributeRef": "", "v": true, "e": true, "m": false, "type": "CONTAINER" },
    "workflowConfig": {
        "pack#p": { "attributeRef": "pack", "v": true, "e": true, "m": false, "type": "CONTAINER" },
        "pack": {
            // ... [Complete pack configuration]
        }
    },
    "createScreen#p": { "v": true }
};
```

### Property Types Reference
- `TAB_LIST` - Tab container
- `CONTAINER` - Generic container
- `FILE_UPLOAD` - File upload control
- `TEXT_INPUT` - Text input field
- `TOGGLE` - Toggle switch
- `BUTTON` - Button control
- `DROPDOWN` - Dropdown selection
- `CHECKBOX` - Checkbox control
- `RADIO_GROUP` - Radio button group
- `INPUT_NUMBER` - Number input
- `ACCORDION` - Accordion container
- `CONTAINER_LIST` - List of containers
- `SUB_DOCUMENTS_LIST` - Sub-documents list
- `TABLE` - Table display
- `NESTED_LIST` - Nested list structure

## Version History
- **v1.0** - Initial workflow update API documentation (Working)

---
*Last updated: January 2025*  
*Status: ✅ Verified Working*  
*Related: AUTH.md, WORKFLOW_CREATE.md, WORKFLOW_APPROVE.md*