from fastapi import APIRouter, UploadFile, File
from backend.rag import load_document, split_text, create_vector_store

import shutil
import os

router = APIRouter()

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    # Uploaded file ko temp folder me save karo
    temp_file_path = f"temp_{file.filename}"
    with open(temp_file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Process the document
    documents = load_document(temp_file_path)

    chunks = split_text(documents)
    
    if chunks:
        success, message = create_vector_store(chunks)
        if not success:
            from fastapi import HTTPException
            raise HTTPException(status_code=500, detail=message)
        result = {"message": message}
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="No text chunks found in document. Please ensure it has readable text.")


    # Temp file delete kar do
    os.remove(temp_file_path)
    
    return result