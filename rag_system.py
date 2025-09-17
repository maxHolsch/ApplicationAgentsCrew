import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
from openai import OpenAI
import tiktoken
from tools.document_loader import DocumentLoader


class RAGSystem:
    """RAG (Retrieval-Augmented Generation) system for application documents"""

    def __init__(self, openai_api_key: str, collection_name: str = "applications"):
        self.client = OpenAI(api_key=openai_api_key)
        self.collection_name = collection_name

        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = None
        self.document_loader = DocumentLoader()

        # Initialize tokenizer for text chunking
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def chunk_text(self, text: str, max_tokens: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks based on token count"""
        tokens = self.tokenizer.encode(text)
        chunks = []

        start = 0
        while start < len(tokens):
            end = min(start + max_tokens, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text = self.tokenizer.decode(chunk_tokens)
            chunks.append(chunk_text)

            # Move start position with overlap
            start = end - overlap
            if start <= 0 or end >= len(tokens):
                break

        return chunks

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a list of texts using OpenAI"""
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=texts
            )
            return [embedding.embedding for embedding in response.data]
        except Exception as e:
            print(f"Error getting embeddings: {e}")
            return []

    def create_collection(self, force_recreate: bool = False):
        """Create or get the ChromaDB collection"""
        try:
            if force_recreate:
                try:
                    self.chroma_client.delete_collection(name=self.collection_name)
                    print(f"Deleted existing collection: {self.collection_name}")
                except:
                    pass

            self.collection = self.chroma_client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Application documents for RAG system"}
            )
            print(f"Collection '{self.collection_name}' ready")
        except Exception as e:
            print(f"Error creating collection: {e}")
            raise

    def index_documents(self, force_reindex: bool = False) -> bool:
        """Load and index all documents into the vector database"""
        try:
            # Create collection
            self.create_collection(force_recreate=force_reindex)

            # Check if collection already has documents (unless force reindex)
            if not force_reindex and self.collection.count() > 0:
                print(f"Collection already contains {self.collection.count()} documents. Use force_reindex=True to rebuild.")
                return True

            # Load documents
            documents = self.document_loader.load_all_documents()
            if not documents:
                print("No documents found to index")
                return False

            # Process each document
            all_chunks = []
            all_metadatas = []
            all_ids = []

            for doc_idx, doc in enumerate(documents):
                # Chunk the document
                chunks = self.chunk_text(doc['content'])

                for chunk_idx, chunk in enumerate(chunks):
                    all_chunks.append(chunk)
                    all_metadatas.append({
                        'filename': doc['filename'],
                        'filepath': doc['filepath'],
                        'type': doc['type'],
                        'chunk_id': chunk_idx,
                        'total_chunks': len(chunks)
                    })
                    all_ids.append(f"{doc['filename']}_{chunk_idx}")

            # Get embeddings in batches
            batch_size = 100
            for i in range(0, len(all_chunks), batch_size):
                batch_chunks = all_chunks[i:i + batch_size]
                batch_metadatas = all_metadatas[i:i + batch_size]
                batch_ids = all_ids[i:i + batch_size]

                # Get embeddings for this batch
                embeddings = self.get_embeddings(batch_chunks)
                if not embeddings:
                    print(f"Failed to get embeddings for batch starting at index {i}")
                    continue

                # Add to collection
                self.collection.add(
                    documents=batch_chunks,
                    metadatas=batch_metadatas,
                    ids=batch_ids,
                    embeddings=embeddings
                )

                print(f"Indexed batch {i//batch_size + 1}/{(len(all_chunks) + batch_size - 1)//batch_size}")

            total_chunks = self.collection.count()
            print(f"Successfully indexed {len(documents)} documents into {total_chunks} chunks")
            return True

        except Exception as e:
            print(f"Error indexing documents: {e}")
            return False

    def search(self, query: str, n_results: int = 10, document_type: str = None) -> List[Dict[str, Any]]:
        """Search for relevant document chunks"""
        try:
            if not self.collection:
                self.create_collection()

            # Get query embedding
            query_embedding = self.get_embeddings([query])[0]

            # Prepare where clause for filtering by document type
            where_clause = None
            if document_type:
                where_clause = {"type": {"$eq": document_type}}

            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_clause,
                include=["documents", "metadatas", "distances"]
            )

            # Format results
            formatted_results = []
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i],
                    'relevance_score': 1 - results['distances'][0][i]  # Convert distance to similarity score
                })

            return formatted_results

        except Exception as e:
            print(f"Error searching documents: {e}")
            return []

    def get_relevant_context(self, query: str, max_tokens: int = 2000) -> str:
        """Get relevant context for a query, respecting token limits"""
        results = self.search(query, n_results=20)

        context_parts = []
        current_tokens = 0

        for result in results:
            content = result['content']
            content_tokens = len(self.tokenizer.encode(content))

            if current_tokens + content_tokens > max_tokens:
                break

            context_parts.append(f"[From {result['metadata']['filename']}]:\n{content}")
            current_tokens += content_tokens

        return "\n\n---\n\n".join(context_parts)

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the indexed documents"""
        if not self.collection:
            return {"error": "Collection not initialized"}

        try:
            count = self.collection.count()
            # Get sample of documents to analyze types
            sample_results = self.collection.get(limit=100, include=["metadatas"])

            doc_types = {}
            filenames = set()

            for metadata in sample_results['metadatas']:
                doc_type = metadata.get('type', 'unknown')
                doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
                filenames.add(metadata.get('filename', ''))

            return {
                "total_chunks": count,
                "unique_documents": len(filenames),
                "document_types": doc_types,
                "sample_files": list(filenames)[:10]
            }
        except Exception as e:
            return {"error": f"Failed to get stats: {e}"}


if __name__ == "__main__":
    # Test the RAG system
    import os
    from dotenv import load_dotenv

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY in your .env file")
        exit(1)

    rag = RAGSystem(api_key)

    # Index documents
    print("Indexing documents...")
    success = rag.index_documents(force_reindex=True)

    if success:
        # Test search
        print("\nTesting search...")
        results = rag.search("research and innovation")
        print(f"Found {len(results)} results")

        for i, result in enumerate(results[:3]):
            print(f"\n{i+1}. Relevance: {result['relevance_score']:.3f}")
            print(f"   File: {result['metadata']['filename']}")
            print(f"   Content: {result['content'][:200]}...")

        # Get stats
        print("\nRAG System Stats:")
        stats = rag.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")