# React Frontend Setup

## Quick Start

1. **Install Flask CORS** (for API from React dev server):
   ```bash
   pip install flask-cors
   ```

2. **Start the Flask backend**:
   ```bash
   python main.py
   ```
   Backend runs at http://localhost:8080

3. **Start the React frontend**:
   ```bash
   cd frontend && npm run dev
   ```
   Frontend runs at http://localhost:5173 and proxies API requests to the backend.

## API Routes

The frontend expects JSON API endpoints. Add these to your Flask app by ensuring `api_routes.py` is in the same directory as `main.py`. The registration is already added in `main.py`:

```python
from api_routes import register_api_routes
register_api_routes(app)
```

## File Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatBot.jsx
│   │   ├── JobCard.jsx
│   │   ├── Navbar.jsx
│   │   └── ScoreCircle.jsx
│   ├── context/
│   │   └── AuthContext.jsx
│   ├── pages/
│   │   ├── CandidateDashboard.jsx
│   │   ├── JobApplications.jsx
│   │   ├── Landing.jsx
│   │   └── RecruiterDashboard.jsx
│   ├── utils/
│   │   └── api.js
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── tailwind.config.js
├── postcss.config.js
└── vite.config.js
```
