# DeepBrix Troubleshooting Guide

This guide covers common issues and their solutions when setting up and running DeepBrix.

## Table of Contents

1. [Database Connection Issues](#database-connection-issues)
2. [Frontend Installation Issues](#frontend-installation-issues)
3. [Backend Issues](#backend-issues)
4. [Docker Issues](#docker-issues)
5. [API Issues](#api-issues)

---

## Database Connection Issues

### Issue: "Could not translate host name to address"

**Error Message:**
```
psql: error: could not translate host name "db.reurihfxdkucnucvwqbc.supabase.co" to address: nodename nor servname provided, or not known
```

**Cause:** DNS resolution failure - your system cannot resolve the Supabase hostname.

**Solutions:**

#### Solution 1: Check Internet Connection
```bash
# Test if you can reach Supabase
ping db.reurihfxdkucnucvwqbc.supabase.co

# If ping fails, check your internet connection
```

#### Solution 2: Use IP Address (Temporary)
```bash
# Find the IP address
nslookup db.reurihfxdkucnucvwqbc.supabase.co

# Or use dig
dig db.reurihfxdkucnucvwqbc.supabase.co

# Update your .env with the IP address (not recommended for production)
DATABASE_URL=postgresql+asyncpg://postgres:PASSWORD@IP_ADDRESS:5432/postgres
```

#### Solution 3: Flush DNS Cache

**macOS:**
```bash
sudo dscacheutil -flushcache
sudo killall -HUP mDNSResponder
```

**Linux:**
```bash
sudo systemd-resolve --flush-caches
# or
sudo /etc/init.d/nscd restart
```

**Windows:**
```cmd
ipconfig /flushdns
```

#### Solution 4: Use Alternative DNS Server

**macOS:**
```bash
# Add Google DNS or Cloudflare DNS
# System Preferences → Network → Advanced → DNS
# Add: 8.8.8.8, 8.8.4.4 (Google) or 1.1.1.1, 1.0.0.1 (Cloudflare)
```

**Linux:**
```bash
# Edit /etc/resolv.conf
sudo nano /etc/resolv.conf

# Add:
nameserver 8.8.8.8
nameserver 8.8.4.4
```

#### Solution 5: Use Supabase SQL Editor Instead

If psql connection fails, use the Supabase dashboard:

1. Go to your Supabase project dashboard
2. Click **SQL Editor**
3. Click **New query**
4. Copy contents of `backend/db/init.sql`
5. Paste and click **Run**

### Issue: "Connection refused" or "Connection timeout"

**Solutions:**

1. **Check Supabase project status:**
   - Go to Supabase dashboard
   - Ensure project is active (not paused)

2. **Verify connection string:**
   ```bash
   # Test connection
   psql "postgresql://postgres:PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres" -c "SELECT version();"
   ```

3. **Check firewall:**
   - Ensure port 5432 is not blocked
   - Check corporate firewall/VPN settings

4. **Try session pooler:**
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres.PROJECT_REF:PASSWORD@aws-REGION.pooler.supabase.com:5432/postgres
   ```

### Issue: "SSL connection required"

**Solution:**

Add SSL mode to connection string:
```env
DATABASE_URL=postgresql+asyncpg://postgres:PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres?sslmode=require
```

---

## Frontend Installation Issues

### Issue: "ENOTEMPTY: directory not empty" during npm install

**Error Message:**
```
npm error ENOTEMPTY: directory not empty, rename '/path/to/node_modules/package'
```

**Cause:** Corrupted node_modules or interrupted previous installation.

**Solution:**

```bash
# Navigate to frontend directory
cd frontend

# Remove node_modules and lock files
rm -rf node_modules package-lock.json

# Clear npm cache
npm cache clean --force

# Reinstall dependencies
npm install

# If still fails, try with legacy peer deps
npm install --legacy-peer-deps
```

### Issue: "Cannot find module" errors

**Solution:**

```bash
cd frontend

# Clean install
rm -rf node_modules package-lock.json .next
npm cache clean --force
npm install

# If using pnpm (recommended)
pnpm store prune
pnpm install
```

### Issue: TypeScript errors during development

**Cause:** Missing type definitions or incorrect tsconfig.

**Solution:**

```bash
# Install missing types
npm install --save-dev @types/node @types/react @types/react-dom

# Restart TypeScript server in VS Code
# Command Palette (Cmd+Shift+P) → "TypeScript: Restart TS Server"
```

### Issue: "Module not found: Can't resolve 'tailwindcss-animate'"

**Solution:**

```bash
cd frontend
npm install tailwindcss-animate
```

---

## Backend Issues

### Issue: "ModuleNotFoundError" for Python packages

**Solution:**

```bash
cd backend

# Reinstall dependencies
pip install -r requirements.txt

# Or in Docker
docker-compose exec backend pip install -r requirements.txt
```

### Issue: "Stockfish not found"

**Error:** `FileNotFoundError: [Errno 2] No such file or directory: '/usr/games/stockfish'`

**Solutions:**

#### In Docker (Automatic):
The Dockerfile installs Stockfish automatically. Rebuild:
```bash
docker-compose build backend
```

#### Local Development:

**macOS:**
```bash
brew install stockfish

# Update .env
STOCKFISH_PATH=/opt/homebrew/bin/stockfish
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install stockfish

# Update .env
STOCKFISH_PATH=/usr/games/stockfish
```

**Windows:**
1. Download from https://stockfishchess.org/download/
2. Extract to a folder
3. Update .env:
   ```
   STOCKFISH_PATH=C:/path/to/stockfish.exe
   ```

### Issue: "Groq API key invalid"

**Solution:**

1. Verify your API key at https://console.groq.com
2. Ensure no extra spaces in `.env`:
   ```env
   GROQ_API_KEY=gsk_your_key_here
   ```
3. Restart the backend:
   ```bash
   docker-compose restart backend
   ```

### Issue: "watsonx.ai authentication failed"

**Solution:**

1. Verify credentials at https://www.ibm.com/watsonx
2. Check all three required variables:
   ```env
   WATSONX_API_KEY=your_key
   WATSONX_PROJECT_ID=your_project_id
   WATSONX_URL=https://us-south.ml.cloud.ibm.com
   ```
3. Ensure the URL matches your region

### Issue: "pgvector extension not found"

**Error:** `UndefinedObject: type "vector" does not exist`

**Solution:**

1. **In Supabase:**
   - Go to Database → Extensions
   - Enable "vector" extension

2. **In local PostgreSQL:**
   ```bash
   # Install pgvector
   git clone https://github.com/pgvector/pgvector.git
   cd pgvector
   make
   sudo make install
   
   # Enable in database
   psql -d deepbrix -c "CREATE EXTENSION vector;"
   ```

---

## Docker Issues

### Issue: "Port already in use"

**Error:** `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solution:**

```bash
# Find process using the port
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Issue: "Cannot connect to Docker daemon"

**Solution:**

```bash
# Start Docker Desktop (macOS/Windows)
# Or start Docker service (Linux)
sudo systemctl start docker

# Verify Docker is running
docker ps
```

### Issue: "Build failed" or "Image not found"

**Solution:**

```bash
# Clean rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Issue: "Volume mount failed"

**Solution:**

```bash
# Check file permissions
ls -la backend/db/init.sql

# Ensure Docker has access to the directory
# Docker Desktop → Settings → Resources → File Sharing
```

---

## API Issues

### Issue: "CORS error" in browser

**Error:** `Access to fetch at 'http://localhost:8000' from origin 'http://localhost:3000' has been blocked by CORS policy`

**Solution:**

1. Check `CORS_ORIGINS` in `.env`:
   ```env
   CORS_ORIGINS=http://localhost:3000,http://localhost:3001
   ```

2. Restart backend:
   ```bash
   docker-compose restart backend
   ```

### Issue: "404 Not Found" for API endpoints

**Solution:**

1. Check API is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Verify endpoint path:
   - API endpoints are prefixed with `/api`
   - Example: `http://localhost:8000/api/analyze`

3. Check API documentation:
   - Open http://localhost:8000/docs

### Issue: "Request timeout" during analysis

**Cause:** Chess analysis takes time (30-60 seconds for a full game).

**Solution:**

1. Increase timeout in `frontend/lib/api.ts`:
   ```typescript
   timeout: 120000, // 2 minutes
   ```

2. Or in axios request:
   ```typescript
   await api.analyzeGame(pgn, playerName, { timeout: 120000 })
   ```

### Issue: "Knowledge base not found" in chat

**Solution:**

Run the ingestion script:
```bash
docker-compose exec backend python ingestion/ingest_knowledge.py
```

---

## General Debugging Tips

### Enable Debug Logging

**Backend:**
```env
# In .env
ENVIRONMENT=development
```

**Frontend:**
```bash
# Check browser console (F12)
# Check Network tab for API requests
```

### Check Logs

```bash
# Backend logs
docker-compose logs backend

# Frontend logs
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f backend
```

### Verify Environment Variables

```bash
# In backend container
docker-compose exec backend env | grep GROQ
docker-compose exec backend env | grep WATSONX
docker-compose exec backend env | grep DATABASE

# Check if .env is loaded
docker-compose config
```

### Test Database Connection

```bash
# From backend container
docker-compose exec backend python -c "
from db.database import engine
import asyncio

async def test():
    async with engine.begin() as conn:
        result = await conn.execute('SELECT version()')
        print(result.fetchone())

asyncio.run(test())
"
```

### Reset Everything

```bash
# Nuclear option - start fresh
docker-compose down -v
rm -rf frontend/node_modules frontend/.next
rm -rf backend/__pycache__ backend/**/__pycache__
docker-compose build --no-cache
docker-compose up
```

---

## Getting Help

If you're still experiencing issues:

1. **Check the logs:**
   ```bash
   docker-compose logs backend > backend.log
   docker-compose logs frontend > frontend.log
   ```

2. **Verify your setup:**
   - All API keys are correct
   - Database is accessible
   - All services are running

3. **Search for similar issues:**
   - Check GitHub issues
   - Search Stack Overflow
   - Review Supabase documentation

4. **Ask for help:**
   - Include error messages
   - Share relevant logs
   - Describe what you've tried

---

## Quick Reference

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
docker-compose restart frontend
```

### View Service Status

```bash
docker-compose ps
```

### Access Service Shell

```bash
# Backend
docker-compose exec backend bash

# Frontend
docker-compose exec frontend sh
```

### Check Service Health

```bash
# Backend
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000
```

### Clean Up

```bash
# Stop services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Remove images
docker-compose down --rmi all