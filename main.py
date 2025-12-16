# from langchain_ollama.llms import OllamaLLM
# from langchain_core.prompts import ChatPromptTemplate
# from vector import retriever

# model = OllamaLLM(model="llama3.2")

# template = """
# You are an exeprt in answering questions about a pizza restaurant

# Here are some relevant reviews: {reviews}

# Here is the question to answer: {question}
# """
# prompt = ChatPromptTemplate.from_template(template)
# chain = prompt | model

# while True:
#     print("\n\n-------------------------------")
#     question = input("Ask your question (q to quit): ")
#     print("\n\n")
#     if question == "q":
#         break
    
#     reviews = retriever.invoke(question)
#     result = chain.invoke({"reviews": reviews, "question": question})
#     print(result)





















import streamlit as st
import os
from vector import add_file_to_db, get_retriever, clear_db
from langchain_ollama.llms import OllamaLLM


# ---------------------------
# CLEAR VECTOR DB ON FIRST LOAD
# ---------------------------
if "db_cleared" not in st.session_state:
    clear_db()
    st.session_state.db_cleared = True

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="Universal File Q&A", layout="wide")

st.title("📂 Universal File Q&A (RAG App)")

# ---------------------------
# SESSION STATE INIT
# ---------------------------
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = set()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------------------------
# MODELS
# ---------------------------
model = OllamaLLM(model="llama3.2")
retriever = get_retriever()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------------------------
# SIDEBAR – FILE UPLOAD
# ---------------------------
with st.sidebar:
    st.header("📁 Upload Files")

    files = st.file_uploader(
        "Upload PDF, TXT, CSV, DOCX",
        type=["pdf", "txt", "csv", "docx"],  # Accept specific file types
        accept_multiple_files=True
    )

    if files:
        for file in files:
            if file.name not in st.session_state.uploaded_files:
                file_path = os.path.join(UPLOAD_DIR, file.name)

                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())

                result = add_file_to_db(file_path)
                st.session_state.uploaded_files.add(file.name)

                st.success(f"✅ {file.name} indexed")
            else:
                st.info(f"ℹ️ {file.name} already uploaded")

# ---------------------------
# CHAT HISTORY DISPLAY
# ---------------------------
st.subheader("💬 Chat")

for chat in st.session_state.chat_history:
    with st.chat_message("user"):
        st.write(chat["question"])
    with st.chat_message("assistant"):
        st.write(chat["answer"])

# ---------------------------
# QUESTION INPUT
# ---------------------------
question = st.chat_input("Ask a question about your files...")

if question:
    with st.chat_message("user"):
        st.write(question)

    # Retrieve documents
    try:
        docs = retriever.invoke(question)
    except AttributeError:
        docs = retriever.get_relevant_documents(question)

    if not docs:
        answer = "❌ No relevant information found in your files."
    else:
        if isinstance(docs[0], str):
            context = "\n\n".join(docs)
        else:
            context = "\n\n".join([d.page_content for d in docs])

        prompt = f"""
Use ONLY the following extracted file text to answer.

Context:
{context}

Question:
{question}

Answer:
"""
        answer = model.invoke(prompt)

    with st.chat_message("assistant"):
        st.write(answer)

    # Save chat
    st.session_state.chat_history.append({
        "question": question,
        "answer": answer
    })























# import streamlit as st
# import os
# from vector import add_file_to_db, get_retriever
# from langchain_ollama.llms import OllamaLLM

# st.title("📂 Universal File Q&A RAG App")

# model = OllamaLLM(model="llama3.2")
# retriever = get_retriever()

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# # ---------------------------
# # FILE UPLOAD
# # ---------------------------
# files = st.file_uploader(
#     "Upload any file (PDF, CSV, TXT, DOCX, JPG, PNG)",
#     type=None,  # Accept ALL file types
#     accept_multiple_files=True
# )

# if files:
#     for file in files:
#         file_path = os.path.join(UPLOAD_DIR, file.name)

#         with open(file_path, "wb") as f:
#             f.write(file.getbuffer())

#         result = add_file_to_db(file_path)
#         st.success(f"{file.name}: {result}")

# # ---------------------------
# # QUESTION ANSWERING
# # ---------------------------
# question = st.text_input("Ask a question about your files:")

# if st.button("Ask"):
#     # docs = retriever.invoke(question)
#     docs = list(dict.fromkeys([d.page_content for d in retriever.invoke(question)]))

#     # context = "\n\n".join([d.page_content[:400] for d in docs])

#     if not docs:
#         st.error("❌ No relevant information found in your uploaded files.")
#     else:
#         context = "\n\n".join([d.page_content for d in docs])

#     prompt = f"""
# Use ONLY the following extracted file text when answering:

# {context}

# Question: {question}

# Answer:
# """
#     answer = model.invoke(prompt)
#     st.write(answer)






