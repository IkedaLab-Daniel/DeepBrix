#!/bin/bash

# DeepBrix Supabase Database Initialization Script
# This script initializes the Supabase database with the required schema

set -e  # Exit on error

echo "======================================"
echo "DeepBrix Supabase Initialization"
echo "======================================"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please copy .env.example to .env and fill in your credentials."
    exit 1
fi

# Source environment variables
source .env

# Extract database connection details from DATABASE_URL
if [ -z "$DATABASE_URL" ]; then
    echo "❌ Error: DATABASE_URL not set in .env"
    exit 1
fi

echo "📋 Checking prerequisites..."

# Check if psql is installed
if ! command -v psql &> /dev/null; then
    echo "❌ Error: psql is not installed"
    echo ""
    echo "Install PostgreSQL client:"
    echo "  macOS:   brew install postgresql"
    echo "  Ubuntu:  sudo apt-get install postgresql-client"
    echo "  Windows: Download from https://www.postgresql.org/download/windows/"
    exit 1
fi

echo "✅ psql found"

# Test DNS resolution
SUPABASE_HOST=$(echo $DATABASE_URL | sed -n 's/.*@\([^:]*\):.*/\1/p')
echo ""
echo "🔍 Testing DNS resolution for $SUPABASE_HOST..."

if ! host $SUPABASE_HOST &> /dev/null; then
    echo "❌ Error: Cannot resolve $SUPABASE_HOST"
    echo ""
    echo "Possible solutions:"
    echo "1. Check your internet connection"
    echo "2. Flush DNS cache:"
    echo "   macOS:   sudo dscacheutil -flushcache && sudo killall -HUP mDNSResponder"
    echo "   Linux:   sudo systemd-resolve --flush-caches"
    echo "   Windows: ipconfig /flushdns"
    echo "3. Try using Google DNS (8.8.8.8) or Cloudflare DNS (1.1.1.1)"
    echo "4. Use Supabase SQL Editor instead (see SUPABASE_SETUP.md)"
    exit 1
fi

echo "✅ DNS resolution successful"

# Test database connection
echo ""
echo "🔌 Testing database connection..."

# Extract connection string components
DB_USER=$(echo $DATABASE_URL | sed -n 's/.*:\/\/\([^:]*\):.*/\1/p')
DB_PASS=$(echo $DATABASE_URL | sed -n 's/.*:\/\/[^:]*:\([^@]*\)@.*/\1/p')
DB_HOST=$(echo $DATABASE_URL | sed -n 's/.*@\([^:]*\):.*/\1/p')
DB_PORT=$(echo $DATABASE_URL | sed -n 's/.*:\([0-9]*\)\/.*/\1/p')
DB_NAME=$(echo $DATABASE_URL | sed -n 's/.*\/\([^?]*\).*/\1/p')

# Build connection string for psql
PSQL_CONN="postgresql://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_NAME}"

if ! psql "$PSQL_CONN" -c "SELECT version();" &> /dev/null; then
    echo "❌ Error: Cannot connect to database"
    echo ""
    echo "Please check:"
    echo "1. Database credentials in .env are correct"
    echo "2. Supabase project is active (not paused)"
    echo "3. Your IP is not blocked by firewall"
    echo ""
    echo "Alternative: Use Supabase SQL Editor (see SUPABASE_SETUP.md)"
    exit 1
fi

echo "✅ Database connection successful"

# Check if pgvector extension is enabled
echo ""
echo "🔍 Checking pgvector extension..."

PGVECTOR_CHECK=$(psql "$PSQL_CONN" -t -c "SELECT COUNT(*) FROM pg_extension WHERE extname = 'vector';" 2>/dev/null || echo "0")

if [ "$PGVECTOR_CHECK" -eq "0" ]; then
    echo "❌ Error: pgvector extension not enabled"
    echo ""
    echo "Please enable pgvector in Supabase:"
    echo "1. Go to your Supabase dashboard"
    echo "2. Navigate to Database → Extensions"
    echo "3. Search for 'vector' and enable it"
    echo "4. Run this script again"
    exit 1
fi

echo "✅ pgvector extension is enabled"

# Run initialization script
echo ""
echo "🚀 Initializing database schema..."

if psql "$PSQL_CONN" -f backend/db/init.sql; then
    echo ""
    echo "✅ Database initialization successful!"
    echo ""
    echo "Next steps:"
    echo "1. Start the application: docker-compose up --build"
    echo "2. Ingest knowledge base: docker-compose exec backend python ingestion/ingest_knowledge.py"
    echo "3. Access the app at http://localhost:3000"
else
    echo ""
    echo "❌ Error: Database initialization failed"
    echo ""
    echo "Alternative method:"
    echo "1. Go to Supabase dashboard → SQL Editor"
    echo "2. Copy contents of backend/db/init.sql"
    echo "3. Paste and run in SQL Editor"
    exit 1
fi

echo ""
echo "======================================"
echo "✨ Setup Complete!"
echo "======================================"

# Made with Bob
