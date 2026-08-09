# Healthcare Knowledge Base
# Place PDF files containing healthcare information in this directory.
# The RAG system will process all PDFs here and store embeddings in Chroma.
#
# Recommended sources:
# - MedlinePlus (https://medlineplus.gov/)
# - PubMed (https://pubmed.ncbi.nlm.nih.gov/)
# - WHO (https://www.who.int/)
# - CDC (https://www.cdc.gov/)
#
# Run the following to process PDFs:
#   python -c "from App.rag_service import RAGService; r = RAGService(); r.process_and_create_embeddings()"
