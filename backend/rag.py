import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.chains import RetrievalQA
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Absolute path for .env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dotenv_path = os.path.join(BASE_DIR, ".env")
load_dotenv(dotenv_path)

VECTOR_STORE_PATH = os.path.join(BASE_DIR, "vectorstore")

# Global embeddings model
_embeddings = None

def get_embeddings():
    global _embeddings
    if _embeddings is None:
        print("DEBUG: Initializing HuggingFace Embeddings (Free)...")
        _embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return _embeddings

def load_document(file_path: str):
    print(f"DEBUG: Loading document: {file_path}")
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    else:
        loader = TextLoader(file_path)
    return loader.load()

def split_text(documents):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return text_splitter.split_documents(documents)

def create_vector_store(chunks):
    try:
        embeddings = get_embeddings()
        vectorstore = FAISS.from_documents(chunks, embeddings)
        vectorstore.save_local(VECTOR_STORE_PATH)
        return True, "Success: Document indexed for searching!"
    except Exception as e:
        print(f"DEBUG: Error creating vector store: {e}")
        return False, str(e)

def ask_question(question: str):
    """
    Main QA function using Groq (Primary) or OpenAI (Secondary).
    """
    embeddings = get_embeddings()
    index_file = os.path.join(VECTOR_STORE_PATH, "index.faiss")
    
    if not os.path.exists(index_file):
        return "Please upload a document or use Sample Data first."

    vectorstore = FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)
    
    # 🔎 Step 1: Search relevant context
    docs = vectorstore.similarity_search(question, k=10)
    context = "\n\n".join([d.page_content for d in docs])
    
    # 🤖 Step 2: Custom Prompt for High Detail
    from langchain_core.prompts import PromptTemplate
    
    prompt_template = """
    You are a highly detailed and precise AI Assistant. Your task is to extract every relevant detail from the context provided.
    
    RULES:
    1. If the information exists, provide a COMPREHENSIVE and SPECIFIC explanation.
    2. Use lists, bullet points, and headers for clarity.
    3. Include all technical details, names, dates, and hard facts found in the text.
    4. Do not offer summaries; offer descriptions that stay true to the document's depth.
    5. If context is missing, output: "The document does not provide enough specific detail for this query."
    
    CONTEXT:
    {context}
    
    USER QUESTION: {question}
    
    DETAILED RESPONSE:"""
    
    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )

    # 🤖 Step 3: API Models
    llm = None
    groq_key = os.getenv("GROQ_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    try:
        if groq_key and groq_key.startswith("gsk"):
            print("DEBUG: Processing through GROQ (Llama 3.3-70b)...")
            from langchain_groq import ChatGroq
            llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=groq_key, temperature=0.1)
        elif openai_key and "sk-" in openai_key and not openai_key.endswith("xxx"):
            print("DEBUG: Processing through OpenAI...")
            llm = ChatOpenAI(model_name="gpt-4o", api_key=openai_key, temperature=0.1)

        if llm:
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=vectorstore.as_retriever(search_kwargs={"k": 10}),
                chain_type_kwargs={"prompt": PROMPT}
            )
            return qa_chain.run(question)

    except Exception as e:
        print(f"DEBUG: AI Processing Error: {str(e)}")

    # 🛑 Step 4: Full Context Fallback (Better than simple string)
    fallback_header = "⚠️ (AI connection issue/Balance $0). Directly retrieved from file:\n"
    return f"{fallback_header}\n{'-'*30}\n{context}\n{'-'*30}"



if __name__ == "__main__":
    pass


    # Test if it runs locally
    while True:
        q = input("Ask a question: ")
        if q.lower() in ["exit", "quit"]:
            break
        print("Answer:", ask_question(q))