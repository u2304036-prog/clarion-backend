# Step-by-Step: Host Your Job Portal on Firebase

This guide walks you through hosting the **React frontend** on Firebase Hosting.

---

## Step 1: Create a Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Add project"** (or "Create a project")
3. Enter a project name (e.g. `job-portal`)
4. Disable Google Analytics if you don’t need it
5. Click **"Create project"**
6. When it’s ready, click **"Continue"**
7. Copy your **Project ID** (e.g. `job-portal-abc123`) – you’ll use it later

---

## Step 2: Install Firebase CLI

Open Terminal and run:

```bash
npm install -g firebase-tools
```

---

## Step 3: Log In to Firebase

```bash
firebase login
```

A browser window will open. Sign in with your Google account and allow access.

---

## Step 4: Set Your Project ID

1. Open the file: `frontend/.firebaserc`
2. Replace `YOUR_FIREBASE_PROJECT_ID` with your actual Project ID from Step 1  
   Example: `"default": "job-portal-abc123"`

Or from Terminal:

```bash
cd frontend
firebase use YOUR_PROJECT_ID
```

---

## Step 5: Build the Frontend

From the `frontend` folder:

```bash
cd frontend
npm run build
```

This creates a `dist` folder with the production build.

**If you already have a backend URL**, use it when building:

```bash
VITE_API_URL=https://your-backend-url.com npm run build
```

(Replace `https://your-backend-url.com` with your real backend URL, no trailing slash.)

---

## Step 6: Deploy to Firebase

Still in the `frontend` folder:

```bash
firebase deploy
```

You should see output like:

```
✔  Deploy complete!

Hosting URL: https://your-project-id.web.app
```

---

## Step 7: Open Your Site

Open the URL from the deploy output, e.g.:

`https://your-project-id.web.app`

---

## Summary Checklist

- [ ] Create Firebase project and note Project ID  
- [ ] Install: `npm install -g firebase-tools`  
- [ ] Login: `firebase login`  
- [ ] Set project: edit `frontend/.firebaserc` or run `firebase use PROJECT_ID`  
- [ ] Build: `cd frontend && npm run build`  
- [ ] Deploy: `firebase deploy`  

---

## About the Backend (Flask)

Firebase Hosting only serves static files (HTML, CSS, JS). It does **not** run your Flask backend.

- **Local development:** Run Flask locally and use the Vite proxy (as you do now).
- **Production:** You must host the Flask backend elsewhere (e.g. Cloud Run, Railway, Render) and set `VITE_API_URL` when building (Step 5).

Without a hosted backend, the deployed site will load but login, job listings, etc. will fail until the API URL is set and the backend is deployed.
