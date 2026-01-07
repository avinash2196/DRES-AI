"""
RAG Ingestor

Reads educational content from record.txt and creates vector embeddings
stored in ChromaDB for retrieval-augmented generation.
"""

import os
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
import logging

class RAGIngestor:
    def __init__(self, persist_directory="./rag/chroma_db"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)

        # Initialize embeddings
        self.embeddings = SentenceTransformerEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n## ", "\n### ", "\n#### ", "\n", " ", ""]
        )

        # Setup logging
        self.logger = logging.getLogger(self.__class__.__name__)

    def load_documents(self, file_path="record.txt"):
        """Load and split documents from text file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Record file not found: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Create document
        doc = Document(page_content=content, metadata={"source": file_path})

        # Split into chunks
        chunks = self.text_splitter.split_documents([doc])

        self.logger.info(f"Loaded {len(chunks)} document chunks from {file_path}")
        return chunks

    def create_vectorstore(self, documents):
        """Create and persist vector store"""
        # Create Chroma vector store
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            client=self.client,
            collection_name="dixp_educational_records"
        )

        self.logger.info("Vector store created and persisted")
        return vectorstore

    def ingest(self, file_path="record.txt"):
        """Main ingestion pipeline"""
        try:
            self.logger.info("Starting RAG ingestion pipeline...")

            # Load and split documents
            documents = self.load_documents(file_path)

            # Create vector store
            vectorstore = self.create_vectorstore(documents)

            self.logger.info("RAG ingestion completed successfully")
            return vectorstore

        except Exception as e:
            self.logger.error(f"RAG ingestion failed: {e}")
            raise

def main():
    """Command line interface for RAG ingestion"""
    import argparse

    parser = argparse.ArgumentParser(description="RAG Ingestor for DIXP Educational Records")
    parser.add_argument("--file", default="record.txt", help="Path to record file")
    parser.add_argument("--persist-dir", default="./rag/chroma_db", help="Vector store directory")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Create ingestor and run ingestion
    ingestor = RAGIngestor(persist_directory=args.persist_dir)
    vectorstore = ingestor.ingest(file_path=args.file)

    print(f"✅ RAG ingestion completed. Vector store saved to {args.persist_dir}")

if __name__ == "__main__":
    main()