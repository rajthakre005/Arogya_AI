"""
===========================================
 AROGYA AI — RAG Service
===========================================
Mirrors the friend's RAGService architecture:
  • PyPDFLoader to load PDFs
  • RecursiveCharacterTextSplitter for chunking
  • GoogleGenerativeAIEmbeddings for embedding
  • Chroma for vector storage / retrieval

The knowledge base stores healthcare documents
placed inside  data/healthcare_knowledge/
"""

import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()


class RAGService:
    """Healthcare knowledge RAG service using Chroma + Google Generative AI embeddings."""

    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        if not self.gemini_key:
            raise ValueError("Missing GEMINI_API_KEY environment variable")

        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            api_key=self.gemini_key
        )

        # Persist directory for healthcare vector DB
        self.persist_dir = os.path.join(
            os.path.dirname(__file__), "..", "data", "healthcare_vector_db"
        )
        os.makedirs(self.persist_dir, exist_ok=True)

        self.vector_store = Chroma(
            embedding_function=self.embeddings,
            collection_name="healthcare_collection",
            persist_directory=self.persist_dir
        )

    def process_and_create_embeddings(self, file_path: str = None) -> None:
        """
        Load a single PDF, split into chunks, and add to the Chroma vector store.

        If no file_path is provided, all PDFs inside data/healthcare_knowledge/ are processed.
        """
        knowledge_dir = os.path.join(
            os.path.dirname(__file__), "..", "data", "healthcare_knowledge"
        )
        os.makedirs(knowledge_dir, exist_ok=True)

        if file_path:
            pdf_files = [file_path]
        else:
            pdf_files = glob.glob(os.path.join(knowledge_dir, "*.pdf"))

        if not pdf_files:
            print("[RAGService] No PDF files found to process.")
            return

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=128
        )

        for pdf_path in pdf_files:
            print(f"[RAGService] Processing: {pdf_path}")
            loader = PyPDFLoader(pdf_path)
            pages = loader.load()
            chunks = splitter.split_documents(pages)
            self.vector_store.add_documents(chunks)
            print(f"[RAGService] Added {len(chunks)} chunks from {os.path.basename(pdf_path)}")

    def get_retriever(self):
        """Return a Chroma retriever for healthcare knowledge queries."""
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
        return retriever


if __name__ == "__main__":
    print("\n--- Arogya AI RAG Service Test ---")
    rag_service = RAGService()

    # Process all healthcare PDFs in the knowledge directory
    rag_service.process_and_create_embeddings()

    # Test retrieval
    retriever = rag_service.get_retriever()
    print("\nTesting retrieval...")
    docs = retriever.invoke("What are common causes of headaches?")
    for i, doc in enumerate(docs):
        print(f"\n--- Chunk {i+1} ---")
        print(doc.page_content[:200])
