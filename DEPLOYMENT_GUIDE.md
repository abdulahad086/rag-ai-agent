# 🚀 Deployment Guide for AI RAG System

To deploy this application for free, follow these steps using **Render.com**.

## 1. Prepare your GitHub Repository
1. Create a new repository on GitHub.
2. Push all the code to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initialize RAG System"
   git branch -M main
   git remote add origin YOUR_GITHUB_REPO_URL
   git push -u origin main
   ```
   *Note: Your `.env` and `venv` are automatically ignored by the `.gitignore` I created.*

## 2. Deploy on Render.com
1. Go to [Render.com](https://render.com) and sign up.
2. Click **New +** and select **Web Service**.
3. Connect your GitHub repository.
4. **Settings:**
   - **Name:** `ai-rag-system`
   - **Runtime:** `Python`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

## 3. Configure Environment Variables
On Render, go to the **Environment** tab and add these keys:
1. `GROQ_API_KEY`: (Your key: `gsk_...`)
2. `OPENAI_API_KEY`: (Optional, since we use Groq + Free Embeddings)
3. `PYTHON_VERSION`: `3.12.0` (Recommended)

## 🎯 Done!
Render will give you a URL like `https://ai-rag-system.onrender.com`. Your app will be live with all the animations and AI features!

---
**Note on Storage:** Since Render's free tier has an ephemeral file system, any documents you upload will be cleared when the server restarts. For a permanent solution, you would need a cloud vector database like Pinecone (which I can help you set up if you want).
