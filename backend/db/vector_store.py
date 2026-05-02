"""
Vector store operations for RAG using pgvector.
"""
from typing import List, Dict, Any, Optional
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
import numpy as np

from db.models import KnowledgeVector


async def insert_knowledge_vector(
    session: AsyncSession,
    content: str,
    embedding: List[float],
    source_document: str,
    chunk_index: int,
    metadata: Optional[Dict[str, Any]] = None
) -> KnowledgeVector:
    """
    Insert a knowledge vector into the database.
    
    Args:
        session: Database session
        content: Text content
        embedding: Vector embedding
        source_document: Source document name
        chunk_index: Chunk index in document
        metadata: Optional metadata
        
    Returns:
        KnowledgeVector: Created knowledge vector
    """
    knowledge_vector = KnowledgeVector(
        content=content,
        embedding=embedding,
        source_document=source_document,
        chunk_index=chunk_index,
        meta_data=metadata or {}  # Use meta_data column name
    )
    session.add(knowledge_vector)
    await session.flush()
    return knowledge_vector


async def similarity_search(
    session: AsyncSession,
    query_embedding: List[float],
    top_k: int = 5,
    source_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Perform similarity search using cosine distance.
    
    Args:
        session: Database session
        query_embedding: Query vector embedding
        top_k: Number of results to return
        source_filter: Optional filter by source document
        
    Returns:
        List of dictionaries with content, source, and similarity score
    """
    # Convert embedding to string format for pgvector
    embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
    
    # Build query with optional source filter
    if source_filter:
        query = text("""
            SELECT
                id,
                content,
                source_document,
                chunk_index,
                meta_data,
                1 - (embedding <=> :embedding::vector) as similarity
            FROM knowledge_vectors
            WHERE source_document = :source_filter
            ORDER BY embedding <=> :embedding::vector
            LIMIT :top_k
        """)
        result = await session.execute(
            query,
            {"embedding": embedding_str, "top_k": top_k, "source_filter": source_filter}
        )
    else:
        query = text("""
            SELECT
                id,
                content,
                source_document,
                chunk_index,
                meta_data,
                1 - (embedding <=> :embedding::vector) as similarity
            FROM knowledge_vectors
            ORDER BY embedding <=> :embedding::vector
            LIMIT :top_k
        """)
        result = await session.execute(
            query,
            {"embedding": embedding_str, "top_k": top_k}
        )
    
    rows = result.fetchall()
    
    return [
        {
            "id": str(row[0]),
            "content": row[1],
            "source_document": row[2],
            "chunk_index": row[3],
            "metadata": row[4],
            "similarity": float(row[5])
        }
        for row in rows
    ]


async def get_all_knowledge_vectors(
    session: AsyncSession,
    source_document: Optional[str] = None
) -> List[KnowledgeVector]:
    """
    Get all knowledge vectors, optionally filtered by source.
    
    Args:
        session: Database session
        source_document: Optional source document filter
        
    Returns:
        List of KnowledgeVector objects
    """
    query = select(KnowledgeVector)
    
    if source_document:
        query = query.where(KnowledgeVector.source_document == source_document)
    
    result = await session.execute(query)
    return result.scalars().all()


async def delete_knowledge_vectors_by_source(
    session: AsyncSession,
    source_document: str
) -> int:
    """
    Delete all knowledge vectors from a specific source.
    
    Args:
        session: Database session
        source_document: Source document name
        
    Returns:
        Number of deleted vectors
    """
    query = select(KnowledgeVector).where(
        KnowledgeVector.source_document == source_document
    )
    result = await session.execute(query)
    vectors = result.scalars().all()
    
    count = len(vectors)
    for vector in vectors:
        await session.delete(vector)
    
    return count


async def count_knowledge_vectors(
    session: AsyncSession,
    source_document: Optional[str] = None
) -> int:
    """
    Count knowledge vectors, optionally filtered by source.
    
    Args:
        session: Database session
        source_document: Optional source document filter
        
    Returns:
        Count of vectors
    """
    if source_document:
        query = text("""
            SELECT COUNT(*) FROM knowledge_vectors
            WHERE source_document = :source_document
        """)
        result = await session.execute(query, {"source_document": source_document})
    else:
        query = text("SELECT COUNT(*) FROM knowledge_vectors")
        result = await session.execute(query)
    
    return result.scalar()

# Made with Bob
