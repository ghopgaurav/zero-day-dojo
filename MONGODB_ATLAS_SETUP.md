# MongoDB Atlas Setup Guide

## Step 1: Get Your MongoDB Atlas Connection String

1. Log in to [MongoDB Atlas](https://cloud.mongodb.com/)
2. Click on your cluster
3. Click **"Connect"** button
4. Choose **"Connect your application"**
5. Select **Driver: Python** and **Version: 3.12 or later**
6. Copy the connection string (looks like):
   ```
   mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```

## Step 2: Configure Network Access

1. In Atlas, go to **Network Access** (left sidebar)
2. Click **"Add IP Address"**
3. Either:
   - Click **"Allow Access from Anywhere"** (0.0.0.0/0) for testing
   - Or add your specific IP address

## Step 3: Create Database User

1. In Atlas, go to **Database Access** (left sidebar)
2. Click **"Add New Database User"**
3. Choose **Password** authentication
4. Set username and password (remember these!)
5. Set privileges to **"Read and write to any database"**
6. Click **"Add User"**

## Step 4: Update Your .env File

Edit your `.env` file and replace the MONGO_URL:

```bash
# Replace <username>, <password>, and <cluster> with your actual values
MONGO_URL=mongodb+srv://your_username:your_password@cluster0.xxxxx.mongodb.net/zeroday_dojo?retryWrites=true&w=majority

# Keep your Gemini API key
GEMINI_API_KEY=your_actual_gemini_key
```

**Important:** 
- Replace `<username>` with your database username
- Replace `<password>` with your database password (URL encode special characters!)
- Replace `cluster0.xxxxx` with your actual cluster address
- Add `/zeroday_dojo` before the `?` to specify the database name

## Step 5: Update docker-compose.yml

Since you're using Atlas, you can comment out the local MongoDB service:

```yaml
# Comment out or remove the local mongodb service
# mongodb:
#   image: mongo:7.0
#   ...

# Keep other services and update orchestrator environment
orchestrator:
  environment:
    - MONGO_URL=${MONGO_URL}  # Will use Atlas connection from .env
    - MCP_SERVICE_URL=http://mcp_service:8001
    - GEMINI_API_KEY=${GEMINI_API_KEY}
```

## Step 6: Rebuild and Restart

```bash
# Rebuild orchestrator with new dependencies
docker-compose build orchestrator

# Restart services
docker-compose down
docker-compose up -d
```

## Step 7: Verify Connection

```bash
# Check orchestrator logs for connection success
docker logs dojo-orchestrator

# Run a test battle
curl -X POST http://localhost:8000/api/start_battle \
  -H "Content-Type: application/json" \
  -d '{"rounds": 2}'
```

## Step 8: View Data in MongoDB Atlas

1. Go to your Atlas cluster
2. Click **"Browse Collections"**
3. You should see database: **zeroday_dojo**
4. Collections:
   - `battles` - Battle metadata
   - `battle_rounds` - Round-by-round results with context
   - `rl_policies` - RL learning state

## MongoDB Compass Connection

You can also connect MongoDB Compass to Atlas:

1. Open MongoDB Compass
2. Paste your Atlas connection string:
   ```
   mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/zeroday_dojo
   ```
3. Click **Connect**

## Troubleshooting

### Connection Timeout
- Check Network Access whitelist in Atlas
- Verify your IP is allowed

### Authentication Failed
- Double-check username and password
- URL encode special characters in password:
  - `@` → `%40`
  - `#` → `%23`
  - `$` → `%24`
  - etc.

### DNS Resolution Error
- Ensure `dnspython` is installed (already in requirements.txt)
- Check your internet connection

### Example .env File

```bash
GEMINI_API_KEY=AIzaSyAbc123...
MONGO_URL=mongodb+srv://dojouser:MyP%40ssw0rd@cluster0.abc123.mongodb.net/zeroday_dojo?retryWrites=true&w=majority
MCP_SERVICE_URL=http://mcp_service:8001
```

## Benefits of Using Atlas

✅ **Persistent Data** - Data survives container restarts
✅ **Cloud Access** - Access from anywhere
✅ **Automatic Backups** - Built-in backup system
✅ **Scalability** - Easy to scale as needed
✅ **Monitoring** - Built-in performance monitoring
✅ **Free Tier** - 512MB storage free forever
