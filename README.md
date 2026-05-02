# DeepBrix - Chess Cognitive Bias Detector

DeepBrix is a full-stack web application that analyzes chess games to detect cognitive biases in decision-making. It uses Stockfish for chess analysis, Groq's Llama model for pattern reasoning, IBM watsonx.ai's Granite model for knowledge-grounded bias classification, and RAG (Retrieval-Augmented Generation) over psychology and chess literature.

## 🎯 Features

- **PGN Game Analysis**: Upload chess games in PGN format for comprehensive analysis
- **Blunder Detection**: Automatically identifies blunders (cp_loss > 100) and mistakes (cp_loss > 50) using Stockfish
- **Cognitive Bias Classification**: Maps chess mistakes to 8 key cognitive biases:
  - Sunk Cost Fallacy
  - Tunnel Vision
  - Overconfidence Bias
  - Confirmation Bias
  - Availability Heuristic
  - Loss Aversion
  - Anchoring Bias
  - Salience Bias
- **Bias Profile Dashboard**: Visual radar chart showing your cognitive bias scores (0-100)
- **RAG-Powered Chat**: Ask questions about your biases and get grounded responses with citations
- **Interactive Chess Board**: Replay games with blunder highlights and best move suggestions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js 14)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ PGN Upload   │  │  Dashboard   │  │  RAG Chat    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                            │                                     │
│                    API Client (Axios)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
┌────────────────────────────┴────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Stockfish → Groq Llama → RAG → watsonx.ai Granite      │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            │                                     │
│  ┌────────────────────────┴────────────────────────────────┐    │
│  │         PostgreSQL + pgvector (Vector Store)            │    │
│  └──────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **Chess Board**: react-chessboard
- **Charts**: recharts (Radar Chart)
- **HTTP Client**: axios
- **Package Manager**: pnpm

### Backend
- **Framework**: FastAPI (Python)
- **Chess Engine**: Stockfish via python-chess
- **Database**: PostgreSQL with pgvector extension
- **ORM**: SQLAlchemy (async)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2) - runs locally
- **LLM Reasoning**: Groq API (llama-3.1-70b-versatile)
- **RAG Inference**: IBM watsonx.ai (ibm/granite-13b-instruct-v2)

### Infrastructure
- **Containerization**: Docker Compose
- **Services**: PostgreSQL + pgvector, FastAPI backend, Next.js frontend

## 📋 Prerequisites

- Docker and Docker Compose
- Groq API key ([Get one here](https://console.groq.com))
- IBM watsonx.ai API key and Project ID ([Get started here](https://www.ibm.com/watsonx))
- **Database**: Either Supabase PostgreSQL (recommended) or local Docker PostgreSQL
  - For Supabase setup, see [SUPABASE_SETUP.md](SUPABASE_SETUP.md)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd deepbrix
```

### 2. Set Up Environment Variables

Copy the example environment file and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
# Groq API
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-70b-versatile

# IBM watsonx.ai
WATSONX_API_KEY=your_watsonx_api_key_here
WATSONX_PROJECT_ID=your_watsonx_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL=ibm/granite-13b-instruct-v2

# PostgreSQL Database Configuration
# Option 1: Supabase (recommended for production)
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
POSTGRES_USER=postgres
POSTGRES_PASSWORD=YOUR_PASSWORD
POSTGRES_DB=postgres

# Option 2: Local Docker (for development)
# DATABASE_URL=postgresql+asyncpg://deepbrix:deepbrix_password@postgres:5432/deepbrix
# POSTGRES_USER=deepbrix
# POSTGRES_PASSWORD=deepbrix_password
# POSTGRES_DB=deepbrix

# Supabase specific (optional)
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_KEY=your_supabase_anon_key

# Stockfish (installed automatically in Docker)
STOCKFISH_PATH=/usr/games/stockfish
STOCKFISH_DEPTH=15

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### Supabase Setup

If using Supabase PostgreSQL:

1. **Create a Supabase project** at https://supabase.com
2. **Enable pgvector extension**:
   - Go to Database → Extensions
   - Search for "vector" and enable it
3. **Get connection details**:
   - Go to Project Settings → Database
   - Use **Direct Connection** for better pgvector compatibility
   - Format: `postgresql+asyncpg://postgres:PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres`
4. **Update `.env`** with your Supabase credentials
5. **Run database initialization**:
   ```bash
   # The init.sql will run automatically when connecting
   # Or manually run: psql -h db.PROJECT_REF.supabase.co -U postgres -d postgres -f backend/db/init.sql
   ```

**Note**: Supabase's session pooler can also be used, but direct connection is recommended for pgvector operations.

### 3. Start the Application

```bash
docker-compose up --build
```

This will:
- Build and start PostgreSQL with pgvector extension
- Build and start the FastAPI backend (with automatic Stockfish installation)
- Build and start the Next.js frontend
- Initialize the database schema

### 4. Ingest Knowledge Base

In a new terminal, run the knowledge base ingestion script:

```bash
docker-compose exec backend python ingestion/ingest_knowledge.py
```

This will:
- Read all markdown files from `knowledge_base/`
- Generate embeddings using sentence-transformers
- Store vectors in PostgreSQL with pgvector

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📖 Usage

### Analyzing a Chess Game

1. Navigate to http://localhost:3000
2. Upload a PGN file or paste PGN content
3. Optionally enter your player name
4. Click "Analyze Game"
5. Wait for the analysis to complete (30-60 seconds)
6. View your bias profile and blunder analysis

### Viewing Bias Profile

After analysis, you'll see:
- **Radar Chart**: Visual representation of 8 bias scores (0-100)
- **Blunder List**: Each blunder with move, position, and bias classification
- **Pattern Analysis**: AI-generated insights about your decision-making patterns

### Using RAG Chat

1. After analyzing a game, navigate to the Chat page
2. Ask questions about your biases, e.g.:
   - "Why do I keep missing opponent threats?"
   - "How can I improve my tunnel vision?"
   - "What exercises can help with loss aversion?"
3. Receive grounded responses with citations from the knowledge base

## 🔧 Development

### Running Backend Locally (without Docker)

1. Install Python dependencies:

```bash
cd backend
pip install -r requirements.txt
```

2. Install Stockfish:

**Ubuntu/Debian:**
```bash
sudo apt-get install stockfish
```

**macOS:**
```bash
brew install stockfish
```

**Windows:**
Download from [stockfishchess.org](https://stockfishchess.org/download/)

3. Set up PostgreSQL with pgvector:

```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Install pgvector
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

4. Create database:

```bash
createdb deepbrix
psql deepbrix -c "CREATE EXTENSION vector;"
```

5. Run the backend:

```bash
uvicorn main:app --reload
```

### Running Frontend Locally (without Docker)

1. Install dependencies:

```bash
cd frontend
pnpm install
```

2. Run development server:

```bash
pnpm dev
```

### Running Knowledge Base Ingestion

```bash
cd backend
python ingestion/ingest_knowledge.py
```

## 📊 API Endpoints

### POST /api/analyze
Analyze a chess game from PGN content.

**Request:**
```json
{
  "pgn": "1. e4 e5 2. Nf3 Nc6...",
  "player_name": "John Doe"
}
```

**Response:**
```json
{
  "session_id": "uuid",
  "blunders": [...],
  "mistakes": [...],
  "bias_profile": {
    "sunk_cost_fallacy": 45,
    "tunnel_vision": 62,
    ...
  },
  "pattern_analysis": "...",
  "total_moves": 40,
  "game_result": "1-0"
}
```

### GET /api/profile/{session_id}
Retrieve bias profile for a session.

### POST /api/chat
Send a chat message with RAG context.

**Request:**
```json
{
  "session_id": "uuid",
  "message": "Why do I keep missing opponent threats?",
  "history": [...]
}
```

**Response:**
```json
{
  "response": "Based on your game analysis...",
  "sources": [
    {
      "document": "cognitive_biases.md",
      "chunk": 3,
      "relevance": 0.89
    }
  ]
}
```

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
pnpm test
```

## 📁 Project Structure

```
deepbrix/
├── frontend/                   # Next.js frontend
│   ├── app/                   # App router pages
│   ├── components/            # React components
│   ├── lib/                   # Utilities and API client
│   └── package.json
│
├── backend/                    # FastAPI backend
│   ├── main.py                # Application entry point
│   ├── routers/               # API endpoints
│   ├── services/              # Business logic
│   ├── db/                    # Database models and operations
│   ├── ingestion/             # Knowledge base ingestion
│   └── requirements.txt
│
├── knowledge_base/             # RAG knowledge base
│   ├── cognitive_biases.md    # 8 bias definitions
│   ├── chess_psychology.md    # Chess psychology research
│   └── exercises.md           # Debiasing exercises
│
├── bob_sessions/               # Bob task session exports
├── docker-compose.yml         # Multi-service orchestration
├── .env.example               # Environment variables template
└── README.md                  # This file
```

## 🎓 Knowledge Base

The application uses three knowledge base documents:

1. **cognitive_biases.md**: Definitions and chess examples for 8 cognitive biases
2. **chess_psychology.md**: Research on time pressure, pattern recognition, emotions, and tilt
3. **exercises.md**: Targeted debiasing exercises for each bias type

These documents are embedded and stored in pgvector for RAG retrieval.

## 🔍 How It Works

### Analysis Pipeline

1. **PGN Upload**: User uploads a chess game in PGN format
2. **Stockfish Analysis**: Each position is analyzed at depth 15
3. **Blunder Detection**: Moves with cp_loss > 100 are flagged as blunders
4. **Pattern Analysis**: Groq Llama analyzes behavioral patterns across all blunders
5. **RAG Retrieval**: Relevant knowledge base chunks are retrieved using pgvector
6. **Bias Classification**: IBM watsonx.ai Granite classifies biases with grounded context
7. **Profile Generation**: 8 bias scores (0-100) are calculated and returned

### RAG Chat Pipeline

1. **User Message**: User asks a question about their biases
2. **Embedding**: Message is embedded using sentence-transformers
3. **Similarity Search**: Top-k relevant chunks are retrieved from pgvector
4. **Grounded Response**: IBM watsonx.ai Granite generates response with citations
5. **Refinement**: Groq Llama refines for conversational quality
6. **Response**: User receives answer with source citations

## 🐛 Troubleshooting

### Stockfish Not Found

If you see "Stockfish not found" errors:

1. Check that Stockfish is installed: `stockfish --version`
2. Update `STOCKFISH_PATH` in `.env` to the correct path
3. In Docker, Stockfish is automatically installed to `/usr/games/stockfish`

### Database Connection Errors

1. Ensure PostgreSQL is running: `docker-compose ps`
2. Check database credentials in `.env`
3. Verify pgvector extension: `psql deepbrix -c "SELECT * FROM pg_extension WHERE extname = 'vector';"`

### API Key Errors

1. Verify your Groq API key at https://console.groq.com
2. Verify your watsonx.ai credentials at https://www.ibm.com/watsonx
3. Ensure keys are correctly set in `.env`

### Knowledge Base Not Found

Run the ingestion script:
```bash
docker-compose exec backend python ingestion/ingest_knowledge.py
```

## 📝 Exporting Bob Sessions

To export your Bob task sessions for judging:

1. Complete your tasks in Bob
2. Export the session using Bob's export feature
3. Save the exported file to `bob_sessions/` directory
4. The `.gitkeep` file ensures the directory is tracked in git

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **Stockfish**: Open-source chess engine
- **Groq**: Fast LLM inference
- **IBM watsonx.ai**: Enterprise AI platform
- **pgvector**: PostgreSQL vector similarity search
- **sentence-transformers**: Local embedding models
- **shadcn/ui**: Beautiful UI components
- **Next.js**: React framework
- **FastAPI**: Modern Python web framework

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check the API documentation at http://localhost:8000/docs
- Review the knowledge base content in `knowledge_base/`

---

Built with ♟️ by the DeepBrix team