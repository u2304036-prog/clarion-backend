"""
JSON API routes for React SPA integration.
Add to main.py: 
  from api_routes import register_api_routes
  register_api_routes(app)
"""


def register_api_routes(app):
    from flask import jsonify, request, session
    from werkzeug.security import check_password_hash, generate_password_hash
    from sqlite3 import IntegrityError

    def get_db():
        from flask import g
        import sqlite3
        if not hasattr(g, 'database'):
            g.database = sqlite3.connect("users.db", check_same_thread=False)
            g.database.row_factory = sqlite3.Row
        return g.database

    def is_logged_in(user_type=None):
        if 'user' not in session or 'type' not in session:
            return False
        if user_type and session['type'] != user_type:
            return False
        return True

    @app.route('/api/auth/check')
    def api_auth_check():
        if not is_logged_in():
            return jsonify(logged_in=False)
        return jsonify(
            logged_in=True,
            user_id=session['user'],
            user_type=session['type'],
            email=session.get('email', '')
        )

    @app.route('/api/candidate/login', methods=['POST'])
    def api_candidate_login():
        data = request.get_json() or request.form
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        db = get_db()
        user = db.execute("SELECT id, password FROM candidates WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session['user'] = user['id']
            session['type'] = 'candidate'
            session['email'] = email
            return jsonify(success=True, user_id=user['id'])
        return jsonify(success=False, error='Invalid email or password'), 401

    @app.route('/api/candidate/register', methods=['POST'])
    def api_candidate_register():
        data = request.get_json() or request.form
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        if not all([name, email, password]):
            return jsonify(success=False, error='All fields are required'), 400
        try:
            db = get_db()
            db.execute(
                "INSERT INTO candidates(name, email, password) VALUES(?, ?, ?)",
                (name, email, generate_password_hash(password))
            )
            db.commit()
            return jsonify(success=True)
        except IntegrityError:
            return jsonify(success=False, error='Email already exists'), 400

    @app.route('/api/candidate/dashboard')
    def api_candidate_dashboard():
        if not is_logged_in('candidate'):
            return jsonify(error='Unauthorized'), 401
        db = get_db()
        cand = db.execute(
            "SELECT name, qualification, skills, resume_path, notify_email FROM candidates WHERE id = ?",
            (session['user'],)
        ).fetchone()
        jobs = db.execute(
            "SELECT id, title, location, salary, company, skills FROM jobs ORDER BY created_at DESC"
        ).fetchall()
        notifs = db.execute(
            "SELECT message, timestamp FROM notifications WHERE candidate_id = ? ORDER BY timestamp DESC LIMIT 10",
            (session['user'],)
        ).fetchall()
        applied = db.execute("SELECT job_id FROM applications WHERE candidate_id = ?", (session['user'],)).fetchall()
        applied_ids = [a['job_id'] for a in applied]
        return jsonify(
            candidate=dict(cand) if cand else {},
            jobs=[dict(j) for j in jobs],
            notifications=[dict(n) for n in notifs],
            applied_ids=applied_ids,
            chat_history=session.get('chat_history', [])
        )

    @app.route('/api/candidate/update', methods=['POST'])
    def api_candidate_update():
        if not is_logged_in('candidate'):
            return jsonify(success=False, error='Unauthorized'), 401
        import os
        from main import extractpdf, UPLOAD_FOLDER
        path = None
        file = request.files.get('resume')
        if file and file.filename:
            if not file.filename.lower().endswith('.pdf'):
                return jsonify(success=False, error='Only PDF files are allowed for resumes'), 400
            full_path = os.path.join(UPLOAD_FOLDER, f"candidate_{session['user']}.pdf")
            file.save(full_path)
            path = full_path
            try:
                extractpdf(full_path, 1000, 10)
            except Exception as e:
                return jsonify(success=False, error=f'Resume processing failed: {str(e)}'), 500
        db = get_db()
        try:
            if not path:
                existing = db.execute(
                    "SELECT resume_path FROM candidates WHERE id = ?",
                    (session['user'],)
                ).fetchone()
                path = existing['resume_path'] if existing else None
            db.execute("""
                UPDATE candidates
                SET qualification = ?, skills = ?, resume_path = ?, notify_email = ?
                WHERE id = ?
            """, (
                request.form.get('qualification', '').strip(),
                request.form.get('skills', '').strip(),
                path,
                request.form.get('notify_email', '').strip().lower(),
                session['user']
            ))
            db.commit()
            return jsonify(success=True)
        except Exception as e:
            db.rollback()
            return jsonify(success=False, error=str(e)), 500

    @app.route('/api/candidate/chat', methods=['POST'])
    def api_candidate_chat():
        if not is_logged_in('candidate'):
            return jsonify(error='Unauthorized'), 401
        query = request.get_json() or request.form
        user_query = (query.get('query') or '').strip()
        if not user_query:
            return jsonify(error='Query required'), 400
        from main import chatbot
        DB_CHROMA_PATH = './vectorstore/db_chroma_Job'
        if 'chat_history' not in session:
            session['chat_history'] = []
        history = [(c['question'], c['response']) for c in session['chat_history']]
        response = chatbot(user_query, history, DB_CHROMA_PATH)
        session['chat_history'].append({'question': user_query, 'response': response})
        session.modified = True
        return jsonify(response=response)

    @app.route('/api/recruiter/login', methods=['POST'])
    def api_recruiter_login():
        data = request.get_json() or request.form
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        db = get_db()
        rec = db.execute("SELECT id, password FROM recruiters WHERE email = ?", (email,)).fetchone()
        if rec and check_password_hash(rec['password'], password):
            session['user'] = rec['id']
            session['type'] = 'recruiter'
            session['email'] = email
            return jsonify(success=True, user_id=rec['id'])
        return jsonify(success=False, error='Invalid email or password'), 401

    @app.route('/api/recruiter/register', methods=['POST'])
    def api_recruiter_register():
        data = request.get_json() or request.form
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        company = (data.get('company') or '').strip()
        if not all([name, email, password, company]):
            return jsonify(success=False, error='All fields are required'), 400
        try:
            db = get_db()
            db.execute(
                "INSERT INTO recruiters(name, email, password, company) VALUES(?, ?, ?, ?)",
                (name, email, generate_password_hash(password), company)
            )
            db.commit()
            return jsonify(success=True)
        except IntegrityError:
            return jsonify(success=False, error='Email already exists'), 400

    @app.route('/api/recruiter/dashboard')
    def api_recruiter_dashboard():
        if not is_logged_in('recruiter'):
            return jsonify(error='Unauthorized'), 401
        db = get_db()
        jobs = db.execute(
            "SELECT id, title, company, location, salary, created_at FROM jobs WHERE recruiter_id = ? ORDER BY created_at DESC",
            (session['user'],)
        ).fetchall()
        total_apps = db.execute(
            "SELECT COUNT(*) as c FROM applications a JOIN jobs j ON a.job_id = j.id WHERE j.recruiter_id = ?",
            (session['user'],)
        ).fetchone()['c']
        return jsonify(
            jobs=[dict(j) for j in jobs],
            total_applications=total_apps,
            chat_history=session.get('recruiter_chat_history', [])
        )

    @app.route('/api/recruiter/chat', methods=['POST'])
    def api_recruiter_chat():
        if not is_logged_in('recruiter'):
            return jsonify(error='Unauthorized'), 401
        query = request.get_json() or request.form
        user_query = (query.get('query') or '').strip()
        if not user_query:
            return jsonify(error='Query required'), 400
        from main import chatbot
        DB_CHROMA_PATH = './vectorstore/db_chroma_Resume'
        if 'recruiter_chat_history' not in session:
            session['recruiter_chat_history'] = []
        history = [(c['question'], c['response']) for c in session['recruiter_chat_history']]
        response = chatbot(user_query, history, DB_CHROMA_PATH)
        session['recruiter_chat_history'].append({'question': user_query, 'response': response})
        session.modified = True
        return jsonify(response=response)

    @app.route('/api/job/<int:job_id>/applications')
    def api_job_applications(job_id):
        if not is_logged_in('recruiter'):
            return jsonify(error='Unauthorized'), 401
        db = get_db()
        job = db.execute(
            "SELECT id, title, company FROM jobs WHERE id = ? AND recruiter_id = ?",
            (job_id, session['user'])
        ).fetchone()
        if not job:
            return jsonify(error='Job not found'), 404
        apps = db.execute("""
            SELECT a.id, c.name, c.email, c.qualification, c.skills,
                   a.similarity_score, a.resume_score, a.status, a.applied_at, c.id as candidate_id
            FROM applications a
            JOIN candidates c ON a.candidate_id = c.id
            WHERE a.job_id = ?
            ORDER BY a.similarity_score DESC, a.resume_score DESC
        """, (job_id,)).fetchall()
        return jsonify(job=dict(job), applications=[dict(a) for a in apps])
