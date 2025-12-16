# from langchain_ollama import OllamaEmbeddings
# from langchain_chroma import Chroma
# from langchain_core.documents import Document
# import os
# import pandas as pd

# df = pd.read_csv("realistic_restaurant_reviews.csv")
# embeddings = OllamaEmbeddings(model="mxbai-embed-large")

# db_location = "./chrome_langchain_db"
# add_documents = not os.path.exists(db_location)

# if add_documents:
#     documents = []
#     ids = []
    
#     for i, row in df.iterrows():
#         document = Document(
#             page_content=row["Title"] + " " + row["Review"],
#             metadata={"rating": row["Rating"], "date": row["Date"]},
#             id=str(i)
#         )
#         ids.append(str(i))
#         documents.append(document)
        
# vector_store = Chroma(
#     collection_name="restaurant_reviews",
#     persist_directory=db_location,
#     embedding_function=embeddings
# )

# if add_documents:
#     vector_store.add_documents(documents=documents, ids=ids)
    
# retriever = vector_store.as_retriever(
#     search_kwargs={"k": 5}
# )





















import os
import pandas as pd
import docx
# from PIL import Image
# import pytesseract
# from pypdf import PdfReader
import fitz  # PyMuPDF
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

DB_DIR = "./vector_db"

embeddings = OllamaEmbeddings(model="mxbai-embed-large")
vector_store = Chroma(
    collection_name="rag_files",
    persist_directory=DB_DIR,
    embedding_function=embeddings
)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=50
)


# -----------------------------
#   TEXT EXTRACTION FUNCTIONS
# -----------------------------
def extract_text_from_pdf(path):
    reader = fitz.open(path)
    text = ""
    for page in reader:
        # text += page.extract_text() + "\n"
        page_text = page.get_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_text_from_docx(path):
    doc = docx.Document(path)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text_from_txt(path):
    return open(path, "r", encoding="utf-8", errors="ignore").read()

def extract_text_from_csv(path):
    df = pd.read_csv(path)
    rows = []
    for i, row in df.iterrows():
        rows.append(" ".join([f"{col}: {row[col]}" for col in df.columns]))
    return "\n".join(rows)

# def extract_text_from_image(path):
#     img = Image.open(path)
#     return pytesseract.image_to_string(img)

def extract_file_text(path):
    ext = path.split(".")[-1].lower()

    if ext == "pdf":
        return extract_text_from_pdf(path)
    elif ext == "docx":
        return extract_text_from_docx(path)
    elif ext == "txt":
        return extract_text_from_txt(path)
    elif ext == "csv":
        return extract_text_from_csv(path)
    # elif ext in ["png", "jpg", "jpeg"]:
    #     return extract_text_from_image(path)
    else:
        return None  # unsupported


# -----------------------------
#   UNIVERSAL INGEST FUNCTION
# -----------------------------
def add_file_to_db(path):
    text = extract_file_text(path)

    if not text:
        return f"Unsupported file type: {path}"
    
    # Split into chunks for fast embedding
    chunks = text_splitter.split_text(text)

    # doc = Document(page_content=text, metadata={"source": os.path.basename(path)})
    docs = [
        Document(page_content=chunk, metadata={"source": os.path.basename(path)})
        for chunk in chunks
    ]


    vector_store.add_documents(docs)
    return "File indexed successfully!"

def get_retriever():
    return vector_store.as_retriever(search_kwargs={"k": 5})


def clear_db():
    global vector_store

    try:
        vector_store.delete_collection()
    except Exception:
        pass  # collection may not exist yet

    # 🔁 RE-CREATE collection after deletion
    vector_store = Chroma(
        collection_name="rag_files",
        persist_directory=DB_DIR,
        embedding_function=embeddings
    )















# import os
# import pandas as pd
# import docx
# from PIL import Image
# import pytesseract
# from pypdf import PdfReader
# from langchain_core.documents import Document
# from langchain_ollama import OllamaEmbeddings
# from langchain_chroma import Chroma
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# DB_DIR = "./vector_db"

# embeddings = OllamaEmbeddings(model="mxbai-embed-large")
# vector_store = Chroma(
#     collection_name="rag_files",
#     persist_directory=DB_DIR,
#     embedding_function=embeddings
# )

# text_splitter = RecursiveCharacterTextSplitter(
#     chunk_size=600,
#     chunk_overlap=100
# )


# # -----------------------------
# #   TEXT EXTRACTION FUNCTIONS
# # -----------------------------
# def extract_text_from_pdf(path):
#     reader = PdfReader(path)
#     text = ""
#     for page in reader.pages:
#         # text += page.extract_text() + "\n"
#         page_text = page.extract_text()
#         if page_text:
#             text += page_text + "\n"
#     return text

# def extract_text_from_docx(path):
#     doc = docx.Document(path)
#     return "\n".join([para.text for para in doc.paragraphs])

# def extract_text_from_txt(path):
#     return open(path, "r", encoding="utf-8", errors="ignore").read()

# def extract_text_from_csv(path):
#     df = pd.read_csv(path)
#     rows = []
#     for i, row in df.iterrows():
#         rows.append(" ".join([f"{col}: {row[col]}" for col in df.columns]))
#     return "\n".join(rows)

# def extract_text_from_image(path):
#     img = Image.open(path)
#     return pytesseract.image_to_string(img)

# def extract_file_text(path):
#     ext = path.split(".")[-1].lower()

#     if ext == "pdf":
#         return extract_text_from_pdf(path)
#     elif ext == "docx":
#         return extract_text_from_docx(path)
#     elif ext == "txt":
#         return extract_text_from_txt(path)
#     elif ext == "csv":
#         return extract_text_from_csv(path)
#     elif ext in ["png", "jpg", "jpeg"]:
#         return extract_text_from_image(path)
#     else:
#         return None  # unsupported


# # -----------------------------
# #   UNIVERSAL INGEST FUNCTION
# # -----------------------------
# def add_file_to_db(path):
#     text = extract_file_text(path)

#     if not text:
#         return f"Unsupported file type: {path}"
    
#     # Split into chunks for fast embedding
#     chunks = text_splitter.split_text(text)

#     # doc = Document(page_content=text, metadata={"source": os.path.basename(path)})
#     docs = [
#         Document(page_content=chunk, metadata={"source": os.path.basename(path)})
#         for chunk in chunks
#     ]


#     vector_store.add_documents(docs)
#     return "File indexed successfully!"

# def get_retriever():
#     return vector_store.as_retriever(search_kwargs={"k": 5})



