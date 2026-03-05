# Login/Registration Not Working – Troubleshooting

## Most Likely Cause: Backend Is Not Running

The React frontend sends login/register requests to your **Flask backend**. If the backend is not running or fails to start, those requests fail and login will not work.

---

## Fix 1: Start the Flask Backend (Local Development)

1. Open a terminal in the project folder.
2. Run:
   ```bash
   cd "liya project"
   python3 main.py
   ```
3. You should see: `Running on http://0.0.0.0:8080`
4. If you see an **ImportError** (e.g. langchain), the backend cannot start. See Fix 3 below.

---

## Fix 2: If You Deployed to Firebase

If you use the **deployed site** (e.g. `https://your-project.web.app`):

- The backend must be hosted somewhere (Cloud Run, Railway, Render, etc.).
- The frontend must be built with your backend URL:
  ```bash
  VITE_API_URL=https://your-backend-url.com npm run build
  ```
- Without this, the app tries to call the Firebase URL for the API and gets HTML instead of JSON, so login fails.

---

## Fix 3: Backend Fails to Start (ImportError)

If you see:

```
ImportError: cannot import name 'OpenAIEmbeddings' from 'langchain.embeddings'
```

The backend uses older LangChain APIs. Those imports need to be updated for your installed LangChain version. Until that is fixed, the backend will not start and login cannot work.

---

## Quick Checklist

| Check | Status |
|-------|--------|
| Flask backend running on http://localhost:8080 | |
| Frontend dev server running (npm run dev) | |
| Using the same origin (e.g. http://localhost:5173) | |
| No ImportError when starting main.py | |

---

## How to Verify

1. **Is the backend running?**  
   Open http://localhost:8080 in the browser. You should see the Flask home page, not "connection refused".

2. **Check the browser console (F12 → Console)**  
   On login, look for red errors like:
   - `ECONNREFUSED` → backend not running
   - `Network Error` → backend not reachable
   - `404` → wrong API URL or route

3. **Check the Network tab (F12 → Network)**  
   Click Login and see the request to `/api/candidate/login` or `/api/recruiter/login`:
   - **Failed (red)** → backend not running or wrong URL
   - **200 with HTML** → request hit the wrong server (e.g. Firebase serving `index.html`)
