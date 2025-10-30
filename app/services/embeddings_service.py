"""
Service for creating and managing embeddings with ChromaDB
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
import google.generativeai as genai
from typing import List, Optional
from app.config import settings
from app.utils.logger import app_logger


class EmbeddingsService:
    """Handle embeddings creation and vector search"""

    def __init__(self):
        """Initialize ChromaDB client and Gemini AI"""
        self.chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH,
            settings=ChromaSettings(
                anonymized_telemetry=False
            )
        )
        self.genai_client = genai.configure(api_key=settings.GEMINI_API_KEY)
        self.embedding_model = "text-embedding-ada-002"

    def create_embeddings(self, texts: List[str], model: str = "text-embedding-ada-002") -> List[List[float]]:
        """
        Create embeddings using genai

        Args:
            texts: List of texts to embed
            model: genai embedding model name

        Returns:
            List of embedding vectors
        """
        try:
            response = self.genai_client.embeddings.create(
                model=model,
                input=texts
            )

            embeddings = [item.embedding for item in response.data]
            app_logger.info(f"Created {len(embeddings)} embeddings using {model}")
            return embeddings

        except Exception as e:
            app_logger.error(f"Error creating embeddings: {str(e)}")
            raise

    def store_document_embeddings(
            self,
            document_id: int,
            chunks: List[str],
            collection_name: Optional[str] = None
    ) -> str:
        """
        Store document chunks and their embeddings in ChromaDB

        Args:
            document_id: ID of the document
            chunks: Text chunks to embed
            collection_name: Optional collection name (default: doc_{document_id})

        Returns:
            Collection name used
        """
        if not collection_name:
            collection_name = f"doc_{document_id}"

        try:
            # Get or create collection
            collection = self.chroma_client.get_or_create_collection(
                name=collection_name,
                metadata={"document_id": document_id}
            )

            # Create embeddings
            embeddings = self.create_embeddings(chunks)

            # Prepare data for ChromaDB
            ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    "document_id": document_id,
                    "chunk_index": i,
                    "chunk_length": len(chunk)
                }
                for i, chunk in enumerate(chunks)
            ]

            # Add to collection
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas
            )

            app_logger.info(f"Stored {len(chunks)} chunks in collection '{collection_name}'")
            return collection_name

        except Exception as e:
            app_logger.error(f"Error storing embeddings: {str(e)}")
            raise

    def search_similar_chunks(
            self,
            query: str,
            collection_name: str,
            n_results: int = 5
    ) -> List[dict]:
        """
        Search for similar chunks using query

        Args:
            query: Search query
            collection_name: Collection to search in
            n_results: Number of results to return

        Returns:
            List of matching chunks with metadata
        """
        try:
            collection = self.chroma_client.get_collection(name=collection_name)

            # Create query embedding
            query_embedding = self.create_embeddings([query])[0]

            # Search
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )

            # Format results
            formatted_results = []
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    'id': results['ids'][0][i],
                    'document': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                })

            app_logger.info(f"Found {len(formatted_results)} similar chunks")
            return formatted_results

        except Exception as e:
            app_logger.error(f"Error searching embeddings: {str(e)}")
            raise

    def delete_collection(self, collection_name: str) -> bool:
        """
        Delete a collection from ChromaDB

        Args:
            collection_name: Name of collection to delete

        Returns:
            True if successful
        """
        try:
            self.chroma_client.delete_collection(name=collection_name)
            app_logger.info(f"Deleted collection '{collection_name}'")
            return True
        except Exception as e:
            app_logger.error(f"Error deleting collection: {str(e)}")
            return False