"""
===========================================
 AROGYA AI — RAG Service
===========================================
PyPDFLoader → RecursiveCharacterTextSplitter →
GoogleGenerativeAIEmbeddings → Chroma
"""

import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from backend.config import settings


class RAGService:
    """Healthcare knowledge RAG service using Chroma + Google Generative AI embeddings."""

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("Missing GEMINI_API_KEY environment variable")

        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.GEMINI_API_KEY
        )

        self.persist_dir = os.path.join(
            os.path.dirname(__file__), "..", "..", "data", "healthcare_vector_db"
        )
        os.makedirs(self.persist_dir, exist_ok=True)

        self.vector_store = Chroma(
            embedding_function=self.embeddings,
            collection_name="healthcare_collection",
            persist_directory=self.persist_dir
        )

    def process_and_create_embeddings(self, file_path: str = None) -> None:
        """Load PDFs, split into chunks, and add to Chroma."""
        knowledge_dir = os.path.join(
            os.path.dirname(__file__), "..", "..", "data", "healthcare_knowledge"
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
            chunk_size=settings.RAG_CHUNK_SIZE,
            chunk_overlap=settings.RAG_CHUNK_OVERLAP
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
        return self.vector_store.as_retriever(search_kwargs={"k": settings.RAG_RETRIEVER_K})
