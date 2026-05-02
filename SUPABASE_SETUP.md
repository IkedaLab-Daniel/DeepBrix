# Supabase Setup Guide for DeepBrix

This guide walks you through setting up DeepBrix with Supabase PostgreSQL instead of a local Docker PostgreSQL instance.

## Why Supabase?

- **Managed PostgreSQL**: No need to manage your own database server
- **pgvector Support**: Built-in support for vector similarity search
- **Scalability**: Automatically scales with your application
- **Free Tier**: Generous free tier for development and small projects

## Prerequisites

- A Supabase account (sign up at https://supabase.com)
- Your Groq and IBM watsonx.ai API keys

## Step-by-Step Setup

### 1. Create a Supabase Project

1. Go to https://supabase.com and sign in
2. Click "New Project"
3. Fill in the project details:
   - **Name**: deepbrix (or your preferred name)
   - **Database Password**: Choose a strong password (you'll need this later)
   - **Region**: Choose the closest region to your users
4. Click "Create new project"
5. Wait for the project to be provisioned (takes 1-2 minutes)

### 2. Enable pgvector Extension

1. In your Supabase project dashboard, go to **Database** → **Extensions**
2. Search for "vector"
3. Click the toggle to enable the **vector** extension
4. Confirm the installation

### 3. Get Your Connection Details

1. Go to **Project Settings** → **Database**
2. Scroll down to **Connection string**
3. You'll see two connection options:

#### Option A: Direct Connection (Recommended)
```
Host: db.reurihfxdkucnucvwqbc.supabase.co
Port: 5432
Database: postgres
User: postgres
Password: [Your database password]
```

**Connection String Format:**
```
postgresql+asyncpg://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
```

#### Option B: Session Pooler (Alternative)
```
Host: aws-1-ap-southeast-2.pooler.supabase.com
Port: 5432
Database: postgres
User: postgres.reurihfxdkucnucvwqbc
Password: [Your database password]
```

**Connection String Format:**
```
postgresql+asyncpg://postgres.YOUR_PROJECT_REF:YOUR_PASSWORD@aws-REGION.pooler.supabase.com:5432/postgres
```

**Note**: Use **Direct Connection** for better compatibility with pgvector operations.

### 4. Initialize Database Schema

You have two options to initialize the database:

#### Option A: Using psql (Recommended)

1. Install PostgreSQL client tools if not already installed:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql-client
   
   # macOS
   brew install postgresql
   
   # Windows
   # Download from https://www.postgresql.org/download/windows/
   ```

2. Run the initialization script:
   ```bash
   psql "postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres" -f backend/db/init.sql
   ```

#### Option B: Using Supabase SQL Editor

1. Go to **SQL Editor** in your Supabase dashboard
2. Click "New query"
3. Copy the contents of `backend/db/init.sql`
4. Paste into the SQL editor
5. Click "Run"

### 5. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and update the database configuration:
   ```env
   # PostgreSQL Database Configuration (Supabase)
   DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=YOUR_PASSWORD
   POSTGRES_DB=postgres
   
   # Supabase specific (optional)
   SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
   SUPABASE_KEY=your_supabase_anon_key
   ```

3. Replace:
   - `YOUR_PASSWORD` with your Supabase database password
   - `YOUR_PROJECT_REF` with your project reference (e.g., `reurihfxdkucnucvwqbc`)

4. Add your API keys:
   ```env
   # Groq API
   GROQ_API_KEY=your_groq_api_key_here
   
   # IBM watsonx.ai
   WATSONX_API_KEY=your_watsonx_api_key_here
   WATSONX_PROJECT_ID=your_watsonx_project_id_here
   WATSONX_URL=https://us-south.ml.cloud.ibm.com
   ```

### 6. Update Docker Compose

Since you're using Supabase, you don't need the local PostgreSQL container.

The `docker-compose.yml` file has the PostgreSQL service commented out by default. If it's not commented, comment out the entire `postgres` service section.

### 7. Start the Application

1. Start the backend and frontend services:
   ```bash
   docker-compose up --build
   ```

2. Wait for the services to start (check logs for any errors)

3. The backend will automatically connect to your Supabase database

### 8. Ingest Knowledge Base

Run the knowledge base ingestion script to populate the vector store:

```bash
docker-compose exec backend python ingestion/ingest_knowledge.py
```

This will:
- Read all markdown files from `knowledge_base/`
- Generate embeddings using sentence-transformers
- Store vectors in your Supabase database with pgvector

### 9. Verify Setup

1. Check that the backend is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check the API documentation:
   - Open http://localhost:8000/docs in your browser

3. Access the frontend:
   - Open http://localhost:3000 in your browser

4. Verify database connection:
   ```bash
   # Check if tables were created
   psql "postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres" -c "\dt"
   ```

## Troubleshooting

### Connection Refused

**Problem**: Cannot connect to Supabase database

**Solutions**:
1. Verify your connection string is correct
2. Check that your IP is not blocked (Supabase allows all IPs by default)
3. Ensure the database password is correct
4. Try using the session pooler connection string instead

### pgvector Extension Not Found

**Problem**: Error about vector type not existing

**Solutions**:
1. Go to Supabase Dashboard → Database → Extensions
2. Enable the "vector" extension
3. Restart your backend service

### SSL Connection Issues

**Problem**: SSL/TLS connection errors

**Solutions**:
1. Supabase requires SSL connections by default
2. The `asyncpg` driver handles SSL automatically
3. If issues persist, add `?sslmode=require` to your connection string:
   ```
   postgresql+asyncpg://postgres:PASSWORD@db.PROJECT.supabase.co:5432/postgres?sslmode=require
   ```

### Slow Query Performance

**Problem**: Vector similarity searches are slow

**Solutions**:
1. Ensure the vector index was created (check `init.sql`)
2. Consider using the session pooler for better connection management
3. Increase the `lists` parameter in the IVFFlat index for larger datasets
4. Monitor your Supabase database performance in the dashboard

### Connection Pool Exhausted

**Problem**: Too many database connections

**Solutions**:
1. Use the session pooler connection string
2. Adjust connection pool settings in `backend/db/database.py`
3. Monitor active connections in Supabase dashboard

## Supabase Dashboard Features

### Database

- **Table Editor**: View and edit data directly
- **SQL Editor**: Run custom SQL queries
- **Extensions**: Manage PostgreSQL extensions
- **Backups**: Automatic daily backups (paid plans)

### Monitoring

- **Database Health**: CPU, memory, disk usage
- **API Logs**: Track API requests
- **Database Logs**: PostgreSQL logs

### Security

- **Row Level Security (RLS)**: Fine-grained access control (optional for DeepBrix)
- **API Keys**: Manage anon and service role keys
- **SSL Enforcement**: Always-on SSL connections

## Production Considerations

### 1. Connection Pooling

For production, use the session pooler:
```env
DATABASE_URL=postgresql+asyncpg://postgres.PROJECT_REF:PASSWORD@aws-REGION.pooler.supabase.com:5432/postgres
```

### 2. Backups

- Enable automatic backups in Supabase dashboard
- Consider point-in-time recovery (PITR) for critical data
- Export data regularly for additional safety

### 3. Scaling

- Monitor database performance in Supabase dashboard
- Upgrade to a larger instance if needed
- Consider read replicas for high-traffic applications

### 4. Security

- Use environment variables for all credentials
- Never commit `.env` file to version control
- Rotate database passwords regularly
- Enable Row Level Security if needed

### 5. Monitoring

- Set up alerts in Supabase dashboard
- Monitor query performance
- Track vector search latency
- Watch connection pool usage

## Cost Optimization

### Free Tier Limits

- 500 MB database space
- 2 GB bandwidth
- 50,000 monthly active users
- Unlimited API requests

### Tips to Stay Within Free Tier

1. **Optimize Vector Storage**:
   - Use smaller embedding dimensions if possible
   - Clean up old sessions periodically
   - Archive inactive data

2. **Efficient Queries**:
   - Use indexes effectively
   - Limit result sets
   - Cache frequently accessed data

3. **Monitor Usage**:
   - Check Supabase dashboard regularly
   - Set up usage alerts
   - Plan upgrades before hitting limits

## Migration from Local PostgreSQL

If you started with local Docker PostgreSQL and want to migrate to Supabase:

1. **Export data from local database**:
   ```bash
   pg_dump -h localhost -U deepbrix -d deepbrix > backup.sql
   ```

2. **Import to Supabase**:
   ```bash
   psql "postgresql://postgres:PASSWORD@db.PROJECT.supabase.co:5432/postgres" < backup.sql
   ```

3. **Update `.env`** with Supabase connection string

4. **Restart services**:
   ```bash
   docker-compose down
   docker-compose up --build
   ```

## Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)

## Support

For Supabase-specific issues:
- [Supabase Discord](https://discord.supabase.com)
- [Supabase GitHub](https://github.com/supabase/supabase)
- [Supabase Support](https://supabase.com/support)

For DeepBrix issues:
- Check the main README.md
- Review API documentation at http://localhost:8000/docs
- Open an issue on GitHub