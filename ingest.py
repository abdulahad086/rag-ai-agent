# ingest.py
import os
from backend.rag import load_document, split_text, create_vector_store

def main():
    # Directories
    data_dir = os.path.abspath("data")
    pdf_dir = os.path.join(data_dir, "pdfs")
    
    files_to_load = []
    
    # Check PDFs
    if os.path.exists(pdf_dir):
        files_to_load.extend([os.path.join(pdf_dir, f) for f in os.listdir(pdf_dir) if f.endswith(".pdf")])
        
    # Check general data folder
    if os.path.exists(data_dir):
        files_to_load.extend([os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith(".txt")])
    
    if not files_to_load:
        print("No readable files found in data/ or data/pdfs/")
        return

    all_documents = []
    for file_path in files_to_load:
        print(f"Loading {file_path}...")
        try:
            documents = load_document(file_path)
            all_documents.extend(documents)
        except Exception as e:
            print(f"Failed to load {file_path}: {e}")
    
    if not all_documents:
        print("No documents were loaded.")
        return

    print(f"Splitting {len(all_documents)} documents into chunks...")
    chunks = split_text(all_documents)
    print(f"Total chunks created: {len(chunks)}")
    
    if not chunks:
        print("Error: No chunks found. Documents might be empty or unreadable.")
        return

    print(f"Creating vector store in /vectorstore/ folder...")
    create_vector_store(chunks)
    print("Vector store created successfully!")

if __name__ == "__main__":
    main()
