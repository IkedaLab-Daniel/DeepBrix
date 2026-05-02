# Quick Fix Guide for Common Issues

## Issue 1: DNS Resolution Error for Supabase

**Error:**
```
psql: error: could not translate host name "db.reurihfxdkucnucvwqbc.supabase.co" to address
```

### Quick Solutions:

#### Option A: Use Supabase SQL Editor (Easiest)
1. Go to https://supabase.com and sign in
2. Open your project dashboard
3. Click **SQL Editor** in the left sidebar
4. Click **New query**
5. Copy the entire contents of `backend/db/init.sql`
6. Paste into the SQL editor
7. Click **Run** (or press Cmd+Enter)
8. ✅ Done! Your database is initialized

#### Option B: Flush DNS Cache
```bash
# macOS
sudo dscacheutil -flushcache
sudo killall -HUP mDNSResponder

# Then try again
psql "postgresql://postgres:Ikedalab@123@db.reurihfxdkucnucvwqbc.supabase.co:5432/postgres" -f backend/db/init.sql
```

#### Option C: Check Internet Connection
```bash
# Test if you can reach Supabase
ping db.reurihfxdkucnucvwqbc.supabase.co

# If ping fails, check your internet/VPN
```

---

## Issue 2: npm Install Error (ENOTEMPTY)

**Error:**
```
npm error ENOTEMPTY: directory not empty, rename '/path/to/node_modules/lucide-react'
```

### Quick Fix:

```bash
# Navigate to frontend directory
cd frontend

# Clean everything
rm -rf node_modules package-lock.json .next

# Clear npm cache
npm cache clean --force

# Reinstall
npm install

# If still fails, use legacy peer deps
npm install --legacy-peer-deps
```

### Alternative: Use pnpm (Recommended)

```bash
# Install pnpm globally
npm install -g pnpm

# Clean and install
cd frontend
rm -rf node_modules pnpm-lock.yaml .next
pnpm install
```

---

## Complete Setup Steps (After Fixes)

### 1. Initialize Database

**Option A: Supabase SQL Editor**
- Copy `backend/db/init.sql` contents
- Paste in Supabase SQL Editor
- Run the query

**Option B: Using psql (if DNS works)**
```bash
psql "postgresql://postgres:Ikedalab@123@db.reurihfxdkucnucvwqbc.supabase.co:5432/postgres" -f backend/db/init.sql
```

### 2. Install Frontend Dependencies

```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

### 3. Start the Application

```bash
# From project root
docker-compose up --build
```

### 4. Ingest Knowledge Base

```bash
docker-compose exec backend python ingestion/ingest_knowledge.py
```

### 5. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Verification Checklist

- [ ] Supabase project is active
- [ ] pgvector extension is enabled in Supabase
- [ ] Database schema is initialized (tables created)
- [ ] Frontend dependencies installed successfully
- [ ] Backend container is running
- [ ] Frontend container is running
- [ ] Can access http://localhost:8000/health
- [ ] Can access http://localhost:3000
- [ ] Knowledge base is ingested

---

## Still Having Issues?

### Check Logs

```bash
# Backend logs
docker-compose logs backend

# Frontend logs
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f
```

### Verify Environment Variables

```bash
# Check if .env is loaded
cat .env | grep DATABASE_URL
cat .env | grep GROQ_API_KEY
cat .env | grep WATSONX_API_KEY
```

### Test Database Connection

```bash
# From backend container
docker-compose exec backend python -c "
import os
print('DATABASE_URL:', os.getenv('DATABASE_URL'))
"
```

### Reset Everything

```bash
# Nuclear option - start completely fresh
docker-compose down -v
rm -rf frontend/node_modules frontend/.next
docker-compose build --no-cache
docker-compose up
```

---

## Quick Reference Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart a service
docker-compose restart backend

# View logs
docker-compose logs -f backend

# Access backend shell
docker-compose exec backend bash

# Access frontend shell
docker-compose exec frontend sh

# Run ingestion script
docker-compose exec backend python ingestion/ingest_knowledge.py

# Check service status
docker-compose ps
```

---

## Need More Help?

See detailed guides:
- **TROUBLESHOOTING.md** - Comprehensive troubleshooting guide
- **SUPABASE_SETUP.md** - Detailed Supabase setup instructions
- **README.md** - Complete project documentation