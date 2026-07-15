# Deployment Guide: Movie Recommender

This project consists of two parts:
1. **FastAPI Backend** (`main.py`)
2. **Streamlit Frontend** (`app.py`)

## 1. Deploying the FastAPI Backend (e.g., Render, Railway, Heroku)

The easiest free option for backend deployment is [Render](https://render.com).

### Steps for Render:
1. Push this entire project folder to a GitHub repository.
2. Log in to Render and click **New -> Web Service**.
3. Connect your GitHub repository.
4. Configure the web service:
   - **Environment:** `Python`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python3 -m uvicorn main:app --host 0.0.0.0 --port $PORT`
5. **Environment Variables:**
   - Add `TMDB_API_KEY` and set it to your TMDB API key value.
6. Click **Create Web Service**. 
7. Once deployed, Render will give you a public URL (e.g., `https://my-backend.onrender.com`). **Save this URL.**

## 2. Deploying the Streamlit Frontend (Streamlit Community Cloud)

[Streamlit Community Cloud](https://streamlit.io/cloud) is the best free option to host the frontend.

### Steps for Streamlit:
1. Go to Streamlit Community Cloud and log in with your GitHub account.
2. Click **New app**.
3. Select the repository, branch, and set the **Main file path** to `app.py`.
4. Before clicking Deploy, click **Advanced settings...**
5. In the Secrets section, add the `API_BASE` variable to point to your new Render backend URL:
   ```toml
   API_BASE = "https://my-backend.onrender.com"
   ```
   *(Replace with your actual Render URL)*
6. Click **Deploy!**

## Local Testing
If you just want to run both locally, make sure you have run the `setup_venv.bat` script first, then:

**Terminal 1 (Backend):**
```bash
venv\Scripts\activate
uvicorn main:app --reload
```

**Terminal 2 (Frontend):**
```bash
venv\Scripts\activate
streamlit run app.py
```
