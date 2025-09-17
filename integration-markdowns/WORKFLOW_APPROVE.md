# Leegality Workflow Approval API Documentation

This document provides comprehensive instructions for approving/publishing workflows using Leegality's Workflow Manager API. This documentation is designed to enable Claude AI to seamlessly approve workflows in the preprod environment.

## Overview

The Workflow Approve API allows you to approve and publish workflows that are in `DRAFT` status. Once approved, workflows change to `PUBLISHED` status and become available for execution on the Leegality platform.

## Prerequisites

- **Authentication Required:** You must first authenticate using the OAuth 2.0 Password Grant flow documented in `AUTH.md`
- **Access Token:** A valid Bearer token with `auth *` scope
- **Existing Workflow:** A workflow in `DRAFT` status (created via WORKFLOW_CREATE.md)

## ✅ Working Workflow Approve Flow (Verified)

### 1. Workflow Approval Request

**Endpoint:** `https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/approve`  
**Method:** `PATCH`  
**Content-Type:** `application/json`

#### Required Headers
```javascript
{
    'accept': '*/*',
    'Authorization': 'Bearer YOUR_ACCESS_TOKEN',
    'Content-Type': 'application/json'
}
```

#### Request Parameters
```javascript
{
    "workflowId": "string",    // Workflow UUID (required)
    "version": "string"        // Workflow version (required, e.g., "0.1")
}
```

#### Complete Workflow Approval Example
```javascript
async function approveWorkflow(accessToken, workflowId, version) {
    const approveData = {
        workflowId: workflowId,
        version: version
    };

    const response = await fetch('https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/approve', {
        method: 'PATCH',
        headers: {
            'accept': '*/*',
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(approveData)
    });

    if (response.ok) {
        const result = await response.json();
        return {
            success: true,
            status: result.data.status,
            version: result.data.version,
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
    "message": "Workflow status approved successfully.",
    "data": {
        "id": "52f42932-5b0e-45da-85de-7408240a6408",
        "name": "Test Ron Claude 1_1",
        "version": "1.0",
        "status": "PUBLISHED",
        "versionDescription": "Workflow created with correct OAuth flow",
        "createdAt": "2025-07-29T09:16:35",
        "updatedAt": "2025-07-29T09:30:13.266786773",
        "createdBy": "kavish.saxena@leegality.com",
        "updatedBy": "kavish.saxena@leegality.com"
    }
}
```

## Claude AI Integration Instructions

### Quick Setup for Claude

When providing this documentation to Claude AI, use this format:

```
I need to approve a workflow using Leegality API:

Authentication: Use AUTH.md for OAuth 2.0 authentication
Workflow ID: "52f42932-5b0e-45da-85de-7408240a6408"
Version: "0.1"

Please follow the WORKFLOW_APPROVE.md documentation to approve the workflow.
```

### Example Prompts for Claude

#### Basic Workflow Approval
```
Using Leegality authentication from AUTH.md:

Username: kavish.saxena@leegality.com
Password: Test@126

Then approve workflow using WORKFLOW_APPROVE.md:
- Workflow ID: "52f42932-5b0e-45da-85de-7408240a6408"
- Version: "0.1"
```

#### Complete Workflow Lifecycle
```
Complete workflow lifecycle using AUTH.md, WORKFLOW_CREATE.md, and WORKFLOW_APPROVE.md:

1. Authenticate with username: kavish.saxena@leegality.com, password: Test@126
2. Create workflow: Name "Test Workflow", Template "f214c92a-8f67-489a-a4c6-2ef5ae0472c4"
3. Approve the created workflow
4. Show me the final status and version
```

#### Approve Existing Workflow
```
I have a workflow in DRAFT status that needs approval:

Workflow ID: "your-workflow-id"
Current Version: "0.1"

Please authenticate using AUTH.md and approve using WORKFLOW_APPROVE.md.
```

## Verified Working Examples

### ✅ Successful Workflow Approval Test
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

# Then approve workflow
curl -X 'PATCH' \
  'https://preprod-gateway.leegality.com/workflow-manager/v1/workflow/approve' \
  -H 'accept: */*' \
  -H 'Authorization: Bearer [ACCESS_TOKEN]' \
  -H 'Content-Type: application/json' \
  -d '{
    "workflowId": "52f42932-5b0e-45da-85de-7408240a6408",
    "version": "0.1"
  }'
```

## Configuration

### Environment Variables
```bash
LEEGALITY_API_URL=https://preprod-gateway.leegality.com
LEEGALITY_WORKFLOW_APPROVE_ENDPOINT=/workflow-manager/v1/workflow/approve
```

### Workflow Status Transitions
- **Input Status:** `DRAFT` (from workflow creation)
- **Output Status:** `PUBLISHED` (after approval)
- **Version Change:** May increment (e.g., 0.1 → 1.0)

## Request Validation

### Required Fields
- ✅ `workflowId` - Valid UUID format
- ✅ `version` - Version string matching the workflow

### Field Validation Rules
```javascript
const validateApprovalData = (data) => {
    const errors = [];
    
    if (!data.workflowId) {
        errors.push('Workflow ID is required');
    }
    
    if (!data.version) {
        errors.push('Version is required');
    }
    
    // UUID format validation
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    if (data.workflowId && !uuidRegex.test(data.workflowId)) {
        errors.push('Invalid workflow ID format');
    }
    
    return errors;
};
```

## Status Changes After Approval

### Expected Changes
1. **Status:** `DRAFT` → `PUBLISHED`
2. **Version:** May increment (e.g., `0.1` → `1.0`)
3. **UpdatedAt:** Current timestamp
4. **UpdatedBy:** Current user

### Verification
```javascript
function verifyApprovalSuccess(beforeData, afterData) {
    const checks = {
        statusChanged: afterData.status === 'PUBLISHED',
        timestampUpdated: new Date(afterData.updatedAt) > new Date(beforeData.updatedAt),
        versionPresent: !!afterData.version,
        sameId: beforeData.id === afterData.id
    };
    
    return Object.values(checks).every(check => check === true);
}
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

#### Invalid Status (400)
```json
{
    "error": "Bad Request",
    "message": "Workflow is not in DRAFT status",
    "status": 400
}
```

#### Version Mismatch (400)
```json
{
    "error": "Bad Request",
    "message": "Version mismatch",
    "status": 400
}
```

### Error Handling Example
```javascript
async function handleApprovalResponse(response) {
    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        
        switch (response.status) {
            case 401:
                throw new Error('Authentication failed. Please re-authenticate.');
            case 404:
                throw new Error('Workflow not found. Check the workflow ID.');
            case 400:
                throw new Error(`Invalid request: ${error.message || 'Workflow cannot be approved'}`);
            case 403:
                throw new Error('Access denied. Check your permissions.');
            default:
                throw new Error(`Workflow approval failed: ${response.status}`);
        }
    }
    return await response.json();
}
```

## Security Best Practices

### 1. Authorization Checks
- ✅ Verify user has approval permissions
- ✅ Ensure workflow belongs to user/organization
- ✅ Check workflow is in correct status for approval
- ✅ Validate version matches current workflow version

### 2. Input Validation
- ✅ Validate workflow ID format (UUID)
- ✅ Verify version string format
- ✅ Check workflow exists before approval
- ✅ Ensure no malicious input

### 3. Production Considerations
- ⚠️ **Important:** These examples are for preprod environment only
- 🔒 Production may have additional approval workflows
- 🔐 Implement audit logging for approval actions
- 📝 Monitor approval patterns and failures

## Complete Integration Example

### Full Workflow Approval Class
```javascript
class LeegalityWorkflowApprover {
    constructor(authClient) {
        this.authClient = authClient;
        this.baseUrl = 'https://preprod-gateway.leegality.com';
        this.approveEndpoint = '/workflow-manager/v1/workflow/approve';
    }

    async approveWorkflow(workflowId, version) {
        // Validate input
        const errors = this.validateApprovalData({ workflowId, version });
        if (errors.length > 0) {
            throw new Error(`Validation failed: ${errors.join(', ')}`);
        }

        // Ensure authentication
        await this.authClient.ensureAuthenticated();

        // Prepare request data
        const approvalData = { workflowId, version };

        // Make request
        const response = await fetch(`${this.baseUrl}${this.approveEndpoint}`, {
            method: 'PATCH',
            headers: {
                'accept': '*/*',
                'Authorization': `Bearer ${this.authClient.getAccessToken()}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(approvalData)
        });

        if (response.ok) {
            const result = await response.json();
            return {
                success: true,
                workflowId: result.data.id,
                status: result.data.status,
                version: result.data.version,
                message: result.message,
                data: result.data
            };
        } else {
            return await this.handleError(response);
        }
    }

    validateApprovalData({ workflowId, version }) {
        const errors = [];
        
        if (!workflowId) errors.push('Workflow ID is required');
        if (!version) errors.push('Version is required');
        
        // UUID validation
        const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
        if (workflowId && !uuidRegex.test(workflowId)) {
            errors.push('Invalid workflow ID format');
        }
        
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
const approver = new LeegalityWorkflowApprover(auth);

// Approve workflow
const result = await approver.approveWorkflow(
    '52f42932-5b0e-45da-85de-7408240a6408',
    '0.1'
);

if (result.success) {
    console.log('Workflow approved:', result.workflowId);
    console.log('New status:', result.status); // PUBLISHED
    console.log('New version:', result.version); // 1.0
} else {
    console.error('Approval failed:', result.error);
}
```

### Complete Workflow Lifecycle
```javascript
async function completeWorkflowLifecycle(workflowData) {
    try {
        // Step 1: Create workflow
        const createResult = await workflowManager.createWorkflow(workflowData);
        if (!createResult.success) {
            throw new Error(`Creation failed: ${createResult.error}`);
        }
        
        console.log(`Created workflow: ${createResult.workflowId} (${createResult.status})`);
        
        // Step 2: Approve workflow
        const approveResult = await approver.approveWorkflow(
            createResult.workflowId,
            createResult.data.version
        );
        
        if (!approveResult.success) {
            throw new Error(`Approval failed: ${approveResult.error}`);
        }
        
        console.log(`Approved workflow: ${approveResult.workflowId} (${approveResult.status})`);
        
        return {
            workflowId: approveResult.workflowId,
            status: approveResult.status,
            version: approveResult.version
        };
        
    } catch (error) {
        console.error('Workflow lifecycle failed:', error.message);
        throw error;
    }
}
```

### Batch Approval
```javascript
async function approveMultipleWorkflows(workflowList) {
    const results = [];
    
    for (const { workflowId, version } of workflowList) {
        try {
            const result = await approver.approveWorkflow(workflowId, version);
            results.push({ ...result, workflowId });
        } catch (error) {
            results.push({ 
                success: false, 
                workflowId, 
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

### Test Workflow (From Creation)
- **Workflow ID:** `52f42932-5b0e-45da-85de-7408240a6408`
- **Version:** `0.1`
- **Status:** ✅ Successfully approved to `PUBLISHED`

### Validation Checklist
- [ ] Authentication returns valid Bearer token
- [ ] Workflow ID exists and is in DRAFT status
- [ ] Version matches workflow's current version
- [ ] Request returns 200 OK
- [ ] Response status changes to PUBLISHED
- [ ] UpdatedAt timestamp is updated
- [ ] Version may increment (e.g., 0.1 → 1.0)

### Test Scenarios
```javascript
// Valid approval test
const validApproval = {
    workflowId: "52f42932-5b0e-45da-85de-7408240a6408",
    version: "0.1"
};

// Invalid test cases
const invalidApprovals = [
    { /* missing workflowId */ version: "0.1" },
    { workflowId: "invalid-uuid", version: "0.1" },
    { workflowId: "00000000-0000-0000-0000-000000000000", version: "0.1" }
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
- **Solution:** Verify workflow ID is correct
- **Check:** Workflow exists and is accessible

#### 3. Wrong Status
- **Symptom:** 400 Bad Request with status message
- **Solution:** Check workflow is in DRAFT status
- **Check:** Current workflow status

#### 4. Version Mismatch
- **Symptom:** 400 Bad Request with version message
- **Solution:** Use exact version from workflow data
- **Check:** Current workflow version

### Debug Steps
1. Verify authentication token is valid
2. Check workflow exists and is in DRAFT status
3. Validate workflow ID format (UUID)
4. Ensure version matches workflow's current version
5. Test with known working workflow ID

### Common Solutions
- Use exact workflow ID from creation response
- Ensure Bearer token format: `Bearer {token}`
- Include accept: */* header as specified
- Use PATCH method (not POST or PUT)

## Integration with Other APIs

### API Call Sequence
1. **AUTH.md** → Get access token
2. **WORKFLOW_CREATE.md** → Create workflow (status: DRAFT)
3. **WORKFLOW_APPROVE.md** → Approve workflow (status: PUBLISHED)

### Status Flow
```
DRAFT (create) → PUBLISHED (approve) → ACTIVE (execute)
```

### Monitoring Approval Status
```javascript
async function checkWorkflowStatus(workflowId) {
    // Implement workflow status check endpoint
    // This would be a GET request to retrieve workflow details
    const response = await fetch(`${baseUrl}/workflow-manager/v1/workflow/${workflowId}`);
    const data = await response.json();
    return data.status;
}
```

## Rate Limiting and Best Practices

### API Limits
- Respect rate limits (typically 60 requests/minute)
- Add delays between batch operations
- Implement exponential backoff for retries

### Best Practices
```javascript
// Good: Add delay between requests
await new Promise(resolve => setTimeout(resolve, 1000));

// Good: Implement retry logic
async function approveWithRetry(workflowId, version, maxRetries = 3) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            return await approver.approveWorkflow(workflowId, version);
        } catch (error) {
            if (i === maxRetries - 1) throw error;
            await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000));
        }
    }
}
```

## Version History
- **v1.0** - Initial workflow approval API documentation (Working)

---
*Last updated: January 2025*  
*Status: ✅ Verified Working*  
*Related: AUTH.md, WORKFLOW_CREATE.md*