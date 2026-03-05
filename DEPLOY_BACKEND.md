# Deploy Backend (Flask) to Fix Login on Firebase

Your frontend is on Firebase (`clarion-2ff51.web.app`) but the backend is not hosted. Follow these steps to deploy the Flask backend so login works.

---

## Option A: Render (Recommended – Free Tier)

1. Push your project to **GitHub** (if not already).
2. Go to [render.com](https://render.com) and sign up.
3. Click **New** → **Web Service**.
4. Connect your GitHub repo and select the `liya project` folder (or root if the whole repo).
5. Configure:
   - **Name:** `job-portal-api`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn main:app`
6. Add **Environment Variables** in the Render dashboard:
   - `API_BASE`, `API_TYPE`, `API_VERSION`, `embeddings_deployment`, `chat_completion_deployment`, etc. (from your `.env` or current setup)
7. Click **Create Web Service**.
8. Wait for the deploy. Your API URL will be like: `https://job-portal-api-xxxx.onrender.com`

---

## Option B: Railway

1. Go to [railway.app](https://railway.app) and sign up.
2. Click **New Project** → **Deploy from GitHub**.
3. Select your repo.
4. Add `requirements.txt` and ensure `main.py` is at the project root.
5. Set the start command: `gunicorn main:app`
6. Add your environment variables.
7. Deploy and copy the public URL.

---

## After Backend Is Deployed

1. Copy your backend URL (e.g. `https://job-portal-api-xxxx.onrender.com`).
2. Rebuild the frontend with that URL:
   ```bash
   cd frontend
   VITE_API_URL=https://job-portal-api-xxxx.onrender.com npm run build
   ```
3. Redeploy to Firebase:
   ```bash
   firebase deploy
   ```

Login should work after these steps.
