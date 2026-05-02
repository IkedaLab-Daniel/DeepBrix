"""
Knowledge base ingestion script.
Embeds and stores knowledge base documents in pgvector for RAG.

Usage:
    python ingest_knowledge.py
"""
import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import AsyncSessionLocal
from db.vector_store import insert_knowledge_vector, count_knowledge_vectors, delete_knowledge_vectors_by_source
from services.embedding_service import get_embedding_service


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Input text
        chunk_size: Maximum characters per chunk
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to break at sentence boundary
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            
            if break_point > chunk_size // 2:  # Only break if we're past halfway
                chunk = chunk[:break_point + 1]
                end = start + break_point + 1
        
        chunks.append(chunk.strip())
        start = end - overlap
    
    return chunks


async def ingest_document(
    session: AsyncSession,
    file_path: str,
    embedding_service
):
    """
    Ingest a single document into the knowledge base.
    
    Args:
        session: Database session
        file_path: Path to the document
        embedding_service: Embedding service instance
    """
    file_name = os.path.basename(file_path)
    print(f"\nProcessing: {file_name}")
    
    # Read document
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {file_name}: {e}")
        return
    
    # Delete existing vectors for this document
    deleted_count = await delete_knowledge_vectors_by_source(session, file_name)
    if deleted_count > 0:
        print(f"Deleted {deleted_count} existing vectors for {file_name}")
    
    # Chunk the document
    chunks = chunk_text(content)
    print(f"Created {len(chunks)} chunks")
    
    # Embed all chunks (batch processing)
    print("Generating embeddings...")
    embeddings = embedding_service.embed_texts(chunks)
    
    # Insert into database
    print("Inserting into database...")
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        await insert_knowledge_vector(
            session,
            content=chunk,
            embedding=embedding,
            source_document=file_name,
            chunk_index=i,
            metadata={
                "chunk_size": len(chunk),
                "total_chunks": len(chunks)
            }
        )
    
    await session.commit()
    print(f"✓ Successfully ingested {file_name} ({len(chunks)} chunks)")


async def main():
    """Main ingestion function."""
    print("=" * 60)
    print("DeepBrix Knowledge Base Ingestion")
    print("=" * 60)
    
    # Get embedding service
    embedding_service = get_embedding_service()
    
    # Knowledge base directory
    kb_dir = Path(__file__).parent.parent / "knowledge_base"
    
    if not kb_dir.exists():
        print(f"Error: Knowledge base directory not found: {kb_dir}")
        return
    
    # Find all markdown files
    md_files = list(kb_dir.glob("*.md"))
    
    if not md_files:
        print(f"Error: No markdown files found in {kb_dir}")
        return
    
    print(f"\nFound {len(md_files)} documents to ingest:")
    for f in md_files:
        print(f"  - {f.name}")
    
    # Create database session
    async with AsyncSessionLocal() as session:
        # Ingest each document
        for file_path in md_files:
            await ingest_document(session, str(file_path), embedding_service)
        
        # Show final statistics
        print("\n" + "=" * 60)
        print("Ingestion Complete!")
        print("=" * 60)
        
        total_vectors = await count_knowledge_vectors(session)
        print(f"\nTotal vectors in database: {total_vectors}")
        
        for file_path in md_files:
            file_name = file_path.name
            count = await count_knowledge_vectors(session, file_name)
            print(f"  - {file_name}: {count} vectors")
    
    print("\n✓ Knowledge base ingestion successful!")


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
