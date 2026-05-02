# Running DeepBrix Locally (Without Docker)

This guide shows you how to run DeepBrix on your local machine without Docker.

## Prerequisites

- Python 3.11+
- Node.js 20+
- Stockfish chess engine
- Supabase account (for database)

## Quick Start

### 1. Install Stockfish

**macOS:**
```bash
brew install stockfish

# Verify installation
stockfish --version

# Update .env with path
echo "STOCKFISH_PATH=/opt/homebrew/bin/stockfish" >> .env
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install stockfish

# Verify installation
stockfish --version

# Update .env with path
echo "STOCKFISH_PATH=/usr/games/stockfish" >> .env
```

**Windows:**
1. Download from https://stockfishchess.org/download/
2. Extract to `C:\stockfish\`
3. Update .env: `STOCKFISH_PATH=C:\stockfish\stockfish.exe`

### 2. Set Up Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi; print('FastAPI installed')"
python -c "import chess; print('python-chess installed')"
```

### 3. Initialize Database

**Option A: Supabase SQL Editor (Recommended)**
1. Go to https://supabase.com → Your project
2. Click **SQL Editor** → **New query**
3. Copy contents of `backend/db/init.sql`
4. Paste and click **Run**

**Option B: Using psql**
```bash
psql "postgresql://postgres:Ikedalab@123@db.reurihfxdkucnucvwqbc.supabase.co:5432/postgres" -f db/init.sql
```

### 4. Ingest Knowledge Base

```bash
# From backend directory with venv activated
python ingestion/ingest_knowledge.py
```

This will:
- Read all markdown files from `knowledge_base/`
- Generate embeddings using sentence-transformers
- Store vectors in Supabase

### 5. Start Backend Server

```bash
# From backend directory with venv activated
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 6. Set Up Frontend

Open a **new terminal** (keep backend running):

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
# or use pnpm:
# pnpm install

# Start development server
npm run dev
# or:
# pnpm dev
```

Frontend will be available at:
- http://localhost:3000

## Verification

### Test Backend

```bash
# In a new terminal
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","service":"deepbrix-api"}
```

### Test Frontend

Open http://localhost:3000 in your browser. You should see the DeepBrix landing page.

### Test Database Connection

```bash
# From backend directory with venv activated
python -c "
import asyncio
from db.database import engine

async def test():
    async with engine.begin() as conn:
        result = await conn.execute('SELECT version()')
        print('Database connected:', result.fetchone()[0])

asyncio.run(test())
"
```

## Environment Variables

Make sure your `.env` file has:

```env
# API Keys
GROQ_API_KEY=your_groq_api_key
WATSONX_API_KEY=your_watsonx_api_key
WATSONX_PROJECT_ID=your_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com

# Database (Supabase)
DATABASE_URL=postgresql+asyncpg://postgres:PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres

# Stockfish (update with your path)
STOCKFISH_PATH=/opt/homebrew/bin/stockfish  # macOS
# STOCKFISH_PATH=/usr/games/stockfish  # Linux
# STOCKFISH_PATH=C:\stockfish\stockfish.exe  # Windows

# Embeddings
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development Workflow

### Backend Development

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run with auto-reload
uvicorn main:app --reload

# Run tests (if you add them)
pytest

# Check code
python -m pylint main.py
```

### Frontend Development

```bash
cd frontend

# Development server with hot reload
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Troubleshooting

### Backend Issues

**Issue: "ModuleNotFoundError"**
```bash
# Make sure venv is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Issue: "Stockfish not found"**
```bash
# Check Stockfish path
which stockfish  # macOS/Linux
where stockfish  # Windows

# Update STOCKFISH_PATH in .env
```

**Issue: "Database connection failed"**
```bash
# Test connection
psql "postgresql://postgres:PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres" -c "SELECT version();"

# Check .env DATABASE_URL is correct
```

### Frontend Issues

**Issue: "Module not found"**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Issue: "Port 3000 already in use"**
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :3000  # Windows (then kill PID)

# Or use different port
npm run dev -- -p 3001
```

## Running in Production Mode

### Backend

```bash
cd backend
source venv/bin/activate

# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend

```bash
cd frontend

# Build for production
npm run build

# Start production server
npm start
```

## Stopping the Application

### Stop Backend
Press `Ctrl+C` in the terminal running uvicorn

### Stop Frontend
Press `Ctrl+C` in the terminal running npm dev

### Deactivate Python Virtual Environment
```bash
deactivate
```

## Performance Tips

### Backend

1. **Use production ASGI server:**
   ```bash
   pip install gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Enable caching:**
   - Cache Stockfish analysis results
   - Cache embedding computations

3. **Optimize database queries:**
   - Use connection pooling
   - Add indexes for frequent queries

### Frontend

1. **Build for production:**
   ```bash
   npm run build
   npm start
   ```

2. **Enable caching:**
   - Cache API responses
   - Use React Query or SWR

3. **Optimize bundle:**
   - Code splitting
   - Lazy loading components

## Advantages of Local Development

✅ **Faster iteration** - No Docker build time
✅ **Better debugging** - Direct access to logs
✅ **IDE integration** - Full IntelliSense support
✅ **Resource efficient** - No container overhead
✅ **Easy testing** - Direct Python/Node access

## When to Use Docker

- **Production deployment**
- **Team collaboration** (consistent environment)
- **CI/CD pipelines**
- **Multiple services** (if you add more services)

## Next Steps

1. ✅ Backend running on http://localhost:8000
2. ✅ Frontend running on http://localhost:3000
3. ✅ Database initialized in Supabase
4. ✅ Knowledge base ingested

Now you can:
- Test the API at http://localhost:8000/docs
- View the landing page at http://localhost:3000
- Start building additional frontend pages
- Analyze chess games via API

## Additional Resources

- **Backend API Docs**: http://localhost:8000/docs
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **Next.js Documentation**: https://nextjs.org/docs
- **Supabase Documentation**: https://supabase.com/docs

## Need Help?

See other guides:
- **QUICK_FIX.md** - Common issues and solutions
- **TROUBLESHOOTING.md** - Detailed troubleshooting
- **SUPABASE_SETUP.md** - Database setup
- **README.md** - Project overview