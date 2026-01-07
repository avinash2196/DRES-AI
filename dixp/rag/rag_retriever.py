"""
RAG Retriever

Retrieves relevant educational content from ChromaDB vector store
for use in retrieval-augmented generation.
"""

import chromadb
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
import logging

class RAGRetriever:
    def __init__(self, persist_directory="./rag/chroma_db"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)

        # Initialize embeddings (same as ingestor)
        self.embeddings = SentenceTransformerEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        # Load existing vector store
        try:
            self.vectorstore = Chroma(
                client=self.client,
                collection_name="dixp_educational_records",
                embedding_function=self.embeddings
            )
            self.logger = logging.getLogger(self.__class__.__name__)
            self.logger.info("Vector store loaded successfully")
        except Exception as e:
            self.logger = logging.getLogger(self.__class__.__name__)
            self.logger.error(f"Failed to load vector store: {e}")
            self.vectorstore = None

    def retrieve(self, query, k=3):
        """
        Retrieve relevant documents for a query

        Args:
            query (str): Search query
            k (int): Number of documents to retrieve

        Returns:
            list: Retrieved documents with content and metadata
        """
        if not self.vectorstore:
            self.logger.warning("Vector store not available")
            return []

        try:
            # Perform similarity search
            docs = self.vectorstore.similarity_search(query, k=k)

            # Format results
            results = []
            for doc in docs:
                results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": getattr(doc, 'score', None)  # May not be available
                })

            self.logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}...")
            return results

        except Exception as e:
            self.logger.error(f"Retrieval failed: {e}")
            return []

    def retrieve_with_sources(self, query, k=3):
        """
        Retrieve documents with formatted source information

        Args:
            query (str): Search query
            k (int): Number of documents to retrieve

        Returns:
            dict: Formatted results with content and sources
        """
        docs = self.retrieve(query, k=k)

        if not docs:
            return {
                "content": "",
                "sources": [],
                "message": "No relevant information found in our knowledge base."
            }

        # Combine content from all relevant documents
        combined_content = "\n\n".join([doc["content"] for doc in docs])

        # Extract unique sources
        sources = list(set([doc["metadata"].get("source", "Unknown") for doc in docs]))

        return {
            "content": combined_content,
            "sources": sources,
            "message": f"Found {len(docs)} relevant sections from our knowledge base."
        }

def main():
    """Command line interface for testing RAG retrieval"""
    import argparse

    parser = argparse.ArgumentParser(description="RAG Retriever for DIXP Educational Records")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--k", type=int, default=3, help="Number of results to retrieve")
    parser.add_argument("--persist-dir", default="./rag/chroma_db", help="Vector store directory")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Create retriever and search
    retriever = RAGRetriever(persist_directory=args.persist_dir)
    results = retriever.retrieve_with_sources(args.query, k=args.k)

    print(f"Query: {args.query}")
    print(f"Message: {results['message']}")
    print(f"Sources: {results['sources']}")
    print("\nContent:")
    print("-" * 50)
    print(results['content'])

if __name__ == "__main__":
    main()