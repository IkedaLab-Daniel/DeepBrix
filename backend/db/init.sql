-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    pgn_content TEXT NOT NULL,
    player_name VARCHAR(255)
);

-- Create blunders table
CREATE TABLE IF NOT EXISTS blunders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    move_number INTEGER NOT NULL,
    move_san VARCHAR(10) NOT NULL,
    fen TEXT NOT NULL,
    cp_loss INTEGER NOT NULL,
    best_move VARCHAR(10) NOT NULL,
    bias_type VARCHAR(50),
    bias_score INTEGER,
    citation TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create bias_profiles table
CREATE TABLE IF NOT EXISTS bias_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    sunk_cost_fallacy INTEGER DEFAULT 0,
    tunnel_vision INTEGER DEFAULT 0,
    overconfidence_bias INTEGER DEFAULT 0,
    confirmation_bias INTEGER DEFAULT 0,
    availability_heuristic INTEGER DEFAULT 0,
    loss_aversion INTEGER DEFAULT 0,
    anchoring_bias INTEGER DEFAULT 0,
    salience_bias INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id)
);

-- Create knowledge_vectors table for RAG
CREATE TABLE IF NOT EXISTS knowledge_vectors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content TEXT NOT NULL,
    embedding vector(384),  -- all-MiniLM-L6-v2 dimension
    source_document VARCHAR(255) NOT NULL,
    chunk_index INTEGER NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create chat_messages table for conversation history
CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    sources JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_blunders_session_id ON blunders(session_id);
CREATE INDEX IF NOT EXISTS idx_bias_profiles_session_id ON bias_profiles(session_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session_id ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_vectors_source ON knowledge_vectors(source_document);

-- Create vector similarity search index using ivfflat
CREATE INDEX IF NOT EXISTS idx_knowledge_vectors_embedding 
ON knowledge_vectors USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Grant permissions (adjust if needed for production)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO deepbrix;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO deepbrix;

-- Made with Bob
