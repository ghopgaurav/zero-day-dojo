# 🔄 Shadow Engineer Migration Plan

## Current State
- **Testing:** `target_app/app.py` (Simple Python Flask app with SQL injection, path traversal)
- **Language:** Python
- **Vulnerabilities:** Basic web vulnerabilities

## Target State
- **Testing:** `shadow-engineer/backend/server.js` (Complex Node.js app with AWS integration)
- **Language:** JavaScript/Node.js
- **Vulnerabilities:** File upload, CORS, authentication, API abuse, AWS misconfigurations

## Key Differences

### Application Complexity
| Feature | Current (Flask) | Target (Shadow Engineer) |
|---------|----------------|--------------------------|
| Language | Python | Node.js |
| Framework | Flask | Express.js |
| File Size | ~50 lines | ~400+ lines |
| Dependencies | sqlite3, flask | AWS SDK, Deepgram, Multer, Express |
| Endpoints | 3 simple routes | 10+ complex routes |
| External Services | None | AWS Bedrock, S3, Deepgram API |

### Vulnerabilities to Test

#### Current Flask App:
1. SQL Injection (`/login`)
2. Directory Traversal (`/files`)
3. XSS (`/profile`)

#### Shadow Engineer App:
1. **File Upload Vulnerabilities** (`/api/upload-video`)
   - No file type validation
   - No file size limits
   - Memory storage (DoS risk)
   
2. **CORS Misconfiguration**
   - `app.use(cors())` - allows all origins
   
3. **Missing Authentication**
   - No auth on sensitive endpoints
   - `/api/generate-plan` - unauthenticated
   - `/api/progress` - exposes user data
   
4. **API Abuse**
   - No rate limiting
   - Expensive operations (transcription, AI)
   
5. **Input Validation**
   - No validation on user inputs
   - Potential injection in transcript processing
   
6. **AWS Credential Exposure**
   - `.env` file with AWS keys
   - No credential rotation
   
7. **Denial of Service**
   - Large file uploads
   - No timeout on AI operations
   
8. **Information Disclosure**
   - Error messages expose stack traces
   - `/health` endpoint reveals system info

## Migration Steps

### Phase 1: Update Target Container ✅
1. Update `target_shadow_engineer/Dockerfile` to properly build Shadow Engineer
2. Copy all necessary files
3. Install dependencies
4. Configure environment variables

### Phase 2: Update Orchestrator
1. Change target file from `target_app/app.py` to `shadow-engineer/backend/server.js`
2. Update file reading logic for JavaScript
3. Update patch generation for Node.js syntax

### Phase 3: Update Attack Library
1. Create Node.js-specific attacks
2. Update attack patterns for Express.js
3. Add AWS-specific attacks

### Phase 4: Update Blue Agent
1. Update patch templates for JavaScript
2. Add Node.js security best practices
3. Update verification logic

### Phase 5: Update MCP Service
1. Support JavaScript file patching
2. Handle Node.js syntax
3. Update container management

## Recommended Approach

### Option A: Full Migration (Complex, 4-6 hours)
- Migrate entire system to test Shadow Engineer
- Requires extensive changes to all components
- More realistic testing scenario
- Higher risk of breaking existing functionality

### Option B: Hybrid Approach (Moderate, 2-3 hours)
- Keep current Python testing
- Add Shadow Engineer as additional target
- Switch between targets via configuration
- Lower risk, more flexible

### Option C: Simplified Shadow Engineer (Quick, 1-2 hours)
- Create a simplified vulnerable Node.js app based on Shadow Engineer
- Keep similar structure but simpler logic
- Easier to test and patch
- Good middle ground

## Recommendation

I recommend **Option C: Simplified Shadow Engineer** because:

1. **Maintains Current Functionality** - Python testing still works
2. **Realistic Vulnerabilities** - Based on actual Shadow Engineer code
3. **Easier to Patch** - Simpler code means better AI patch generation
4. **Faster Implementation** - Can be done in 1-2 hours
5. **Better Learning** - Clearer examples of vulnerabilities and fixes

## Next Steps

Would you like me to:

1. **Create a simplified Shadow Engineer target** (Recommended)
   - Extract key vulnerable endpoints from Shadow Engineer
   - Create standalone Node.js app with same vulnerabilities
   - Keep it simple for better AI patching

2. **Full migration to Shadow Engineer**
   - Use the complete Shadow Engineer codebase
   - More complex but more realistic
   - Requires AWS credentials and services

3. **Keep current Python app**
   - Continue testing the Flask app
   - It's working well currently
   - Simpler and more reliable

Please let me know which approach you prefer!
