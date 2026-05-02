# DeepBrix Project Implementation Plan

## Project Overview

**DeepBrix** is a full-stack web application that analyzes chess games to detect cognitive biases. It uses Stockfish for chess analysis, Groq's Llama model for pattern reasoning, IBM watsonx.ai's Granite model for knowledge-grounded bias classification, and RAG (Retrieval-Augmented Generation) over psychology/chess literature.

## Implementation Preferences

Based on your requirements, the implementation will include:

✅ **Automatic Stockfish Installation**: Docker backend service will download and install Stockfish during build
✅ **Automatic Database Setup**: Docker Compose will handle schema creation and pgvector extension installation
✅ **Practical Chess Examples**: Knowledge base will focus on practical, chess-specific examples rather than academic citations
✅ **Standard shadcn/ui Components**: Use Card, Button, Dialog, Toast, and other standard shadcn/ui components throughout

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js 14)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ PGN Upload   │  │  Dashboard   │  │  RAG Chat    │          │
│  │    Page      │  │  Bias Profile│  │  Interface   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  │                  │
│         └──────────────────┴──────────────────┘                 │
│                            │                                     │
│                    API Client (Axios)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
┌────────────────────────────┴────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    API Routers                            │   │
│  │  /analyze  │  /profile/{id}  │  /chat                    │   │
│  └──────────────────────────────────────────────────────────┘   │
│         │                  │                  │                  │
│  ┌──────┴──────────────────┴──────────────────┴──────────┐      │
│  │                  Service Layer                         │      │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │      │
│  │  │ Stockfish   │  │    Groq     │  │  watsonx.ai │   │      │
│  │  │  Service    │  │   Service   │  │   Service   │   │      │
│  │  └─────────────┘  └─────────────┘  └─────────────┘   │      │
│  │  ┌─────────────┐  ┌─────────────┐                     │      │
│  │  │ Embedding   │  │    Bias     │                     │      │
│  │  │  Service    │  │   Mapper    │                     │      │
│  │  └─────────────┘  └─────────────┘                     │      │
│  └────────────────────────────────────────────────────────┘      │
│                            │                                     │
│  ┌────────────────────────┴────────────────────────────────┐    │
│  │              Database Layer (PostgreSQL)                 │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │    │
│  │  │   Sessions   │  │   Blunders   │  │ BiasProfiles │  │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  │    │
│  │  ┌──────────────────────────────────────────────────┐   │    │
│  │  │      pgvector (Vector Store for RAG)             │   │    │
│  │  └──────────────────────────────────────────────────┘   │    │
│  └──────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────┴────────────────────────────────────┐
│                    Knowledge Base                                │
│  cognitive_biases.md  │  chess_psychology.md  │  exercises.md   │
└──────────────────────────────────────────────────────────────────┘
```

## Core Pipeline Flow

### 1. Chess Analysis Pipeline (`/analyze` endpoint)

```
PGN Upload
    │
    ├─> Parse with python-chess
    │
    ├─> Stockfish Evaluation (depth=15)
    │   └─> Flag blunders (cp_loss > 100) & mistakes (cp_loss > 50)
    │
    ├─> Extract blunder data:
    │   {move, FEN, cp_loss, best_move, move_number}
    │
    ├─> Groq Llama Pattern Analysis
    │   └─> "Analyze behavioral patterns across all blunders"
    │
    ├─> pgvector Similarity Search
    │   └─> Retrieve relevant bias documentation
    │
    ├─> IBM watsonx.ai Granite Classification
    │   └─> Ground bias classification with citations
    │
    └─> Generate Bias Profile (8 scores: 0-100)
```

### 2. RAG Chat Pipeline (`/chat` endpoint)

```
User Message
    │
    ├─> Embed query (sentence-transformers)
    │
    ├─> pgvector Similarity Search
    │   ├─> Search bias docs
    │   └─> Search user's game data
    │
    ├─> IBM watsonx.ai Granite (Grounded Response)
    │   └─> Inject retrieved context as system prompt
    │
    ├─> Groq Llama (Final Reasoning)
    │   └─> Refine response with conversation history
    │
    └─> Return response + source citations
```

## Technology Stack Details

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **Chess Board**: react-chessboard
- **Charts**: recharts (RadarChart for bias visualization)
- **HTTP Client**: axios
- **Package Manager**: pnpm

### Backend
- **Framework**: FastAPI (Python)
- **Chess Engine**: Stockfish via python-chess
- **Database**: PostgreSQL with pgvector extension
- **ORM**: SQLAlchemy (async)
- **DB Driver**: asyncpg
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **LLM Reasoning**: Groq API (llama-3.1-70b-versatile)
- **RAG Inference**: IBM watsonx.ai (ibm/granite-13b-instruct-v2)
- **Package Manager**: pip with requirements.txt

### Infrastructure
- **Containerization**: Docker Compose
- **Services**: PostgreSQL + pgvector, FastAPI backend, Next.js frontend

## 8 Cognitive Biases to Detect

| Bias | Chess Pattern | Score Range |
|------|---------------|-------------|
| **Sunk Cost Fallacy** | Continues losing attack despite repeated failures | 0-100 |
| **Tunnel Vision** | Misses opponent threats while fixated on own plan | 0-100 |
| **Overconfidence Bias** | Overestimates own piece activity or position | 0-100 |
| **Confirmation Bias** | Repeats same losing plan expecting different result | 0-100 |
| **Availability Heuristic** | Plays first reasonable-looking move without calculation | 0-100 |
| **Loss Aversion** | Panics and plays too fast when behind on time/material | 0-100 |
| **Anchoring Bias** | Copies or mirrors opponent's last move instinctively | 0-100 |
| **Salience Bias** | Ignores quiet non-capturing moves, fixates on captures | 0-100 |

## Project Structure

```
deepbrix/
├── frontend/                        # Next.js 14 application
│   ├── app/
│   │   ├── page.tsx                # Landing + PGN upload
│   │   ├── dashboard/
│   │   │   └── page.tsx            # Bias profile dashboard
│   │   └── chat/
│   │       └── page.tsx            # RAG chat interface
│   ├── components/
│   │   ├── PGNUploader.tsx         # Drag-and-drop PGN upload
│   │   ├── ChessBoard.tsx          # Board with blunder highlights
│   │   ├── BlunderCard.tsx         # Per-move bias card with citation
│   │   ├── BiasRadarChart.tsx      # Recharts radar chart
│   │   └── ChatInterface.tsx       # Multi-turn grounded chat UI
│   ├── lib/
│   │   └── api.ts                  # Axios API client
│   ├── package.json
│   └── next.config.js
│
├── backend/                         # FastAPI application
│   ├── main.py                     # FastAPI entry point
│   ├── routers/
│   │   ├── analysis.py             # POST /analyze
│   │   ├── profile.py              # GET /profile/{session_id}
│   │   └── chat.py                 # POST /chat
│   ├── services/
│   │   ├── stockfish_service.py    # Chess analysis
│   │   ├── groq_service.py         # Groq Llama integration
│   │   ├── watsonx_service.py      # IBM watsonx.ai integration
│   │   ├── embedding_service.py    # Local embeddings
│   │   └── bias_mapper.py          # Bias classification orchestration
│   ├── db/
│   │   ├── database.py             # PostgreSQL + pgvector connection
│   │   ├── models.py               # SQLAlchemy models
│   │   └── vector_store.py         # Embedding + similarity search
│   ├── ingestion/
│   │   └── ingest_knowledge.py     # Standalone ingestion script
│   └── requirements.txt
│
├── knowledge_base/                  # RAG knowledge base
│   ├── cognitive_biases.md         # 8 bias definitions + examples
│   ├── chess_psychology.md         # Chess-specific psychology
│   └── exercises.md                # Debiasing exercises per bias
│
├── bob_sessions/                    # Bob task session exports
│   └── .gitkeep
│
├── docker-compose.yml              # Multi-service orchestration
├── .env.example                    # Environment variable template
└── README.md                       # Project documentation
```

## Implementation Steps

### Phase 1: Project Foundation
1. **Create root structure and configuration files**
   - Initialize project directories
   - Create `.env.example` with all required variables
   - Set up `.gitignore` and `.gitkeep` files
   - Create `docker-compose.yml` with PostgreSQL + pgvector

### Phase 2: Backend Core
2. **Set up FastAPI application structure**
   - Create `main.py` with CORS and router registration
   - Set up project structure (routers, services, db, ingestion)
   - Create `requirements.txt` with all dependencies

3. **Implement database layer**
   - Create SQLAlchemy models (Session, Blunder, BiasProfile)
   - Set up PostgreSQL connection with asyncpg
   - Implement pgvector integration for vector storage
   - Create vector store functions (embed, search)

4. **Implement core services**
   - **Stockfish Service**: Parse PGN, analyze positions, detect blunders
   - **Embedding Service**: Local sentence-transformers embeddings
   - **Groq Service**: Pattern reasoning and chat refinement
   - **watsonx.ai Service**: Grounded bias classification
   - **Bias Mapper**: Orchestrate full pipeline

5. **Implement API routers**
   - **Analysis Router**: Handle PGN upload and full analysis pipeline
   - **Profile Router**: Retrieve bias profiles by session ID
   - **Chat Router**: RAG-powered chat with citations

6. **Create knowledge base ingestion**
   - Implement standalone `ingest_knowledge.py` script
   - Embed and store knowledge base documents in pgvector

### Phase 3: Knowledge Base Content
7. **Create knowledge base files**
   - `cognitive_biases.md`: Definitions + chess examples for 8 biases
   - `chess_psychology.md`: Time pressure, pattern recognition, emotions, tilt
   - `exercises.md`: Targeted puzzles + debiasing exercises per bias

### Phase 4: Frontend Application
8. **Set up Next.js application**
   - Initialize Next.js 14 with App Router
   - Configure Tailwind CSS and shadcn/ui
   - Set up project structure (app, components, lib)
   - Create `package.json` with dependencies

9. **Implement core components**
   - **PGNUploader**: Drag-and-drop file upload with validation
   - **ChessBoard**: Interactive board with react-chessboard
     - Replay moves
     - Highlight blunders (red) and mistakes (orange)
     - Show best move arrows on hover
   - **BlunderCard**: Sidebar with bias classification + citations
   - **BiasRadarChart**: 8-axis radar chart with recharts
     - Color coding: red (>70), amber (>40), green (<40)
   - **ChatInterface**: Multi-turn chat with source citations

10. **Create API client and pages**
    - Implement axios API client in `lib/api.ts`
    - Create landing page with PGN upload
    - Create dashboard page with bias profile visualization
    - Create chat page with RAG interface
    - Add toast notifications for errors

### Phase 5: Integration and Documentation
11. **Docker Compose configuration**
    - PostgreSQL service with pgvector extension
    - Backend service with Stockfish installation
    - Frontend service
    - Shared environment variables

12. **Create comprehensive README**
    - Project overview and features
    - Architecture diagram (ASCII)
    - Setup instructions
    - Stockfish installation guide
    - How to run ingestion script
    - How to export Bob task sessions
    - API documentation links

## Key Implementation Details

### Stockfish Integration
- Use `python-chess` library for PGN parsing and position management
- Run Stockfish at depth 15 for each position
- Calculate centipawn loss: `cp_loss = best_move_eval - played_move_eval`
- Flag blunders: `cp_loss > 100`, mistakes: `cp_loss > 50`
- Return structured data: `{move, fen, cp_loss, best_move, move_number}`

### Groq API Integration
- **Task 1**: Blunder pattern analysis
  - Input: List of blunders with context
  - Output: Behavioral pattern analysis
- **Task 2**: Final chat reasoning
  - Input: watsonx.ai grounded response + history
  - Output: Refined conversational response

### IBM watsonx.ai Integration
- Model: `ibm/granite-13b-instruct-v2`
- Use `ibm-watsonx-ai` Python SDK
- Inject retrieved context as system prompt
- Return generated text with source document references

### RAG Implementation
- **Embedding**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector Store**: PostgreSQL with pgvector extension
- **Retrieval**: Cosine similarity search
- **Context Injection**: Top-k relevant chunks in system prompt
- **Citations**: Include source document name + chunk reference

### Frontend Features
- **ChessBoard Component**:
  - Move-by-move replay
  - Click blunder → open BlunderCard sidebar
  - Hover → show Stockfish best move arrow (green)
  - Color coding: red (blunders), orange (mistakes)

- **BiasRadarChart Component**:
  - 8 axes (one per bias)
  - Dynamic color coding based on score
  - Interactive tooltips with bias descriptions

- **ChatInterface Component**:
  - Multi-turn conversation history
  - Source citations displayed with each response
  - Real-time typing indicators
  - Error handling with toast notifications

## Environment Variables

```env
# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.1-70b-versatile

# IBM watsonx.ai
WATSONX_API_KEY=your_watsonx_api_key
WATSONX_PROJECT_ID=your_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL=ibm/granite-13b-instruct-v2

# PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/deepbrix

# Stockfish
STOCKFISH_PATH=/usr/bin/stockfish

# Embeddings
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Next.js
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Database Schema

### Sessions Table
```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY,
    created_at TIMESTAMP,
    pgn_content TEXT,
    player_name VARCHAR(255)
);
```

### Blunders Table
```sql
CREATE TABLE blunders (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES sessions(id),
    move_number INTEGER,
    move_san VARCHAR(10),
    fen TEXT,
    cp_loss INTEGER,
    best_move VARCHAR(10),
    bias_type VARCHAR(50),
    bias_score INTEGER,
    citation TEXT
);
```

### BiasProfiles Table
```sql
CREATE TABLE bias_profiles (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES sessions(id),
    sunk_cost_fallacy INTEGER,
    tunnel_vision INTEGER,
    overconfidence_bias INTEGER,
    confirmation_bias INTEGER,
    availability_heuristic INTEGER,
    loss_aversion INTEGER,
    anchoring_bias INTEGER,
    salience_bias INTEGER,
    created_at TIMESTAMP
);
```

### Vector Store Table
```sql
CREATE TABLE knowledge_vectors (
    id UUID PRIMARY KEY,
    content TEXT,
    embedding VECTOR(384),  -- all-MiniLM-L6-v2 dimension
    source_document VARCHAR(255),
    chunk_index INTEGER,
    metadata JSONB
);

CREATE INDEX ON knowledge_vectors USING ivfflat (embedding vector_cosine_ops);
```

## API Endpoints

### POST /analyze
**Request**:
```json
{
  "pgn": "1. e4 e5 2. Nf3 Nc6...",
  "player_name": "John Doe"
}
```

**Response**:
```json
{
  "session_id": "uuid",
  "blunders": [
    {
      "move_number": 12,
      "move": "Qh5",
      "fen": "...",
      "cp_loss": 150,
      "best_move": "Nf3",
      "bias_type": "Salience Bias",
      "bias_score": 75,
      "citation": "cognitive_biases.md:chunk_3"
    }
  ],
  "bias_profile": {
    "sunk_cost_fallacy": 45,
    "tunnel_vision": 62,
    "overconfidence_bias": 38,
    "confirmation_bias": 51,
    "availability_heuristic": 70,
    "loss_aversion": 33,
    "anchoring_bias": 28,
    "salience_bias": 75
  }
}
```

### GET /profile/{session_id}
**Response**:
```json
{
  "session_id": "uuid",
  "player_name": "John Doe",
  "created_at": "2026-05-03T07:00:00Z",
  "bias_profile": { ... },
  "total_blunders": 8,
  "total_mistakes": 15
}
```

### POST /chat
**Request**:
```json
{
  "session_id": "uuid",
  "message": "Why do I keep missing opponent threats?",
  "history": [...]
}
```

**Response**:
```json
{
  "response": "Based on your game analysis, you exhibit Tunnel Vision bias...",
  "sources": [
    {
      "document": "cognitive_biases.md",
      "chunk": "Tunnel Vision occurs when...",
      "relevance_score": 0.89
    }
  ]
}
```

## Testing Strategy

### Backend Tests
- Unit tests for each service (Stockfish, Groq, watsonx.ai, embeddings)
- Integration tests for API endpoints
- Database migration tests
- RAG retrieval accuracy tests

### Frontend Tests
- Component unit tests (Jest + React Testing Library)
- E2E tests (Playwright)
- API client tests
- Chess board interaction tests

## Deployment Considerations

### Production Checklist
- [ ] Set up production PostgreSQL with pgvector
- [ ] Configure environment variables securely
- [ ] Install Stockfish binary on production server
- [ ] Run knowledge base ingestion script
- [ ] Set up CORS for production frontend domain
- [ ] Configure rate limiting for API endpoints
- [ ] Set up monitoring and logging
- [ ] Create database backups
- [ ] Document API with FastAPI automatic docs

## Success Criteria

1. ✅ User can upload PGN file and receive bias analysis
2. ✅ Stockfish correctly identifies blunders and mistakes
3. ✅ Groq Llama provides meaningful pattern analysis
4. ✅ IBM watsonx.ai Granite grounds bias classification with citations
5. ✅ RAG chat provides relevant, cited responses
6. ✅ Frontend displays interactive chess board with blunder highlights
7. ✅ Bias radar chart accurately visualizes 8 bias scores
8. ✅ All services run successfully in Docker Compose
9. ✅ Knowledge base ingestion script runs without errors
10. ✅ README provides clear setup and usage instructions

## Next Steps

After reviewing this plan, we can proceed to implementation by switching to **Code mode** to:
1. Generate all project files and directories
2. Implement backend services and API endpoints
3. Create frontend components and pages
4. Set up Docker Compose configuration
5. Write knowledge base content
6. Create comprehensive documentation

## Implementation Checklist

### Docker & Infrastructure
- [ ] Create `docker-compose.yml` with PostgreSQL + pgvector auto-setup
- [ ] Create Dockerfile for backend with automatic Stockfish installation
- [ ] Create Dockerfile for frontend
- [ ] Create database initialization script for schema + pgvector extension
- [ ] Create `.env.example` with all required environment variables

### Backend Implementation
- [ ] Create FastAPI `main.py` with CORS and router registration
- [ ] Implement `requirements.txt` with all dependencies
- [ ] Create SQLAlchemy models (Session, Blunder, BiasProfile, KnowledgeVector)
- [ ] Implement database connection with asyncpg
- [ ] Create vector store functions (embed, search, insert)
- [ ] Implement Stockfish service (PGN parsing, analysis, blunder detection)
- [ ] Implement embedding service (sentence-transformers)
- [ ] Implement Groq service (pattern analysis, chat refinement)
- [ ] Implement watsonx.ai service (grounded classification)
- [ ] Implement bias mapper (orchestration)
- [ ] Create analysis router (POST /analyze)
- [ ] Create profile router (GET /profile/{session_id})
- [ ] Create chat router (POST /chat)
- [ ] Create knowledge base ingestion script

### Knowledge Base Content
- [ ] Write `cognitive_biases.md` (8 biases with practical chess examples)
- [ ] Write `chess_psychology.md` (time pressure, pattern recognition, emotions, tilt)
- [ ] Write `exercises.md` (puzzles + debiasing exercises per bias)

### Frontend Implementation
- [ ] Initialize Next.js 14 with App Router
- [ ] Configure Tailwind CSS and shadcn/ui
- [ ] Create `package.json` with dependencies
- [ ] Implement API client (`lib/api.ts`)
- [ ] Create landing page with PGN upload (`app/page.tsx`)
- [ ] Create dashboard page (`app/dashboard/page.tsx`)
- [ ] Create chat page (`app/chat/page.tsx`)
- [ ] Implement PGNUploader component (shadcn/ui Card + Button)
- [ ] Implement ChessBoard component (react-chessboard)
- [ ] Implement BlunderCard component (shadcn/ui Card + Dialog)
- [ ] Implement BiasRadarChart component (recharts)
- [ ] Implement ChatInterface component (shadcn/ui components)
- [ ] Add toast notifications for errors (shadcn/ui Toast)

### Documentation
- [ ] Create comprehensive README.md
- [ ] Document API endpoints
- [ ] Document setup instructions
- [ ] Document how to run ingestion script
- [ ] Document how to export Bob sessions

### Project Structure
- [ ] Create `bob_sessions/` folder with `.gitkeep`
- [ ] Create `.gitignore` files
- [ ] Verify all directory structures match specification

---

**Plan Status**: ✅ Complete and ready for implementation

**Implementation Approach**:
- ✅ Automatic Stockfish installation in Docker
- ✅ Automatic database schema and pgvector setup
- ✅ Practical chess-focused knowledge base content
- ✅ Standard shadcn/ui components throughout the frontend

Ready to switch to **Code mode** for full-stack implementation!