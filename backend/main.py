
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from backend.rag import ask_question
from backend.upload import router as upload_router
from dotenv import load_dotenv
import os

# Load for environment variables
load_dotenv()

app = FastAPI(title="AI RAG System API")

# Include routers
app.include_router(upload_router)

# Serve status frontend
FRONTEND_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")

@app.get("/")
def index():
    return FileResponse(os.path.join(FRONTEND_PATH, "index.html"))

# IMPORTANT: Mount the entire frontend directory to serve JS and CSS files
app.mount("/", StaticFiles(directory=FRONTEND_PATH), name="frontend")

@app.get("/download-sample")
def download_sample():
    sample_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sample_data.txt")
    return FileResponse(sample_path, filename="sample_data.txt")

class Question(BaseModel):


    question: str

@app.post("/ask")

def ask_endpoint(q: Question):
    """
    Accepts a JSON object with a 'question' key and returns an AI-generated answer based on retrieved documents.
    """
    answer = ask_question(q.question)
    return {"answer": answer}