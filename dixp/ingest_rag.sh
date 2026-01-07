#!/bin/bash
# RAG Ingestion Script for DIXP

echo "Starting RAG ingestion for DIXP educational records..."

# Run the RAG ingestor
python rag/rag_ingestor.py --file record.txt --persist-dir ./rag/chroma_db

if [ $? -eq 0 ]; then
    echo "✅ RAG ingestion completed successfully!"
    echo "Vector database created at ./rag/chroma_db"
else
    echo "❌ RAG ingestion failed!"
    exit 1
fi