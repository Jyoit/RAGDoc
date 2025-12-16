#  Universal File Q&A (RAG Application)

This project is a Retrieval-Augmented Generation (RAG) based application that allows users to upload documents and ask questions based only on the uploaded content.

##  Features
- Upload PDF, DOCX, TXT, CSV files
- Ask natural language questions
- Answers generated only from document content
- Local LLM using Ollama
- Vector search using ChromaDB

##  Tech Stack
- Python
- Streamlit
- LangChain
- ChromaDB
- Ollama (LLMs & Embeddings)

##  How It Works
1. Files are uploaded and text is extracted
2. Text is split into chunks
3. Chunks are embedded and stored in a vector database
4. User question retrieves relevant chunks
5. LLM generates answer using retrieved context

##  Run Locally
```bash
pip install -r requirements.txt
streamlit run main.py
