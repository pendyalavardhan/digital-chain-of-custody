from flask import Flask, render_template, request, redirect, session
import psycopg2
from crypto_helper import generate_file_hash
import os

app = Flask(__name__)
# Secure signing key for session cookie encryption
app.secret_key = 'super_secret_forensic_key_change_this_later'

UPLOAD_FOLDER = 'uploaded_evidence'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Shared memory dictionary to track verification results across redirects
verification_results = {}

def get_db_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="forensics_db",
        user="postgres",       
        password="vardhan"  
    )
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Simple authentication check (Change password here if needed)
        if username == "ADMIN" and password == "forensics2026":
            session['logged_in'] = True
            session['username'] = username
            return redirect('/')
        else:
            return render_template('login.html', error="Invalid Credentials!")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/')
def index():
    if not session.get('logged_in'):
        return redirect('/login')
        
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM evidence_logs ORDER BY timestamp DESC;')
    logs = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', logs=logs, verification_results=verification_results, user=session['username'])

@app.route('/add_evidence', methods=['POST'])
def add_evidence():
    if not session.get('logged_in'):
        return redirect('/login')

    evidence_id = request.form['evidence_id']
    custodian = request.form['custodian']
    action_taken = request.form['action_taken']
    file = request.files['evidence_file']

    if file:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        file_hash = generate_file_hash(file_path)
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO evidence_logs (evidence_id, file_name, file_hash, custodian, action_taken)'
            'VALUES (%s, %s, %s, %s, %s)',
            (evidence_id, file.filename, file_hash, custodian, action_taken)
        )
        conn.commit()
        cur.close()
        conn.close()
        
    return redirect('/')

@app.route('/verify_evidence/<int:log_id>', methods=['POST'])
def verify_evidence(log_id):
    if not session.get('logged_in'):
        return redirect('/login')

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT file_hash, file_name FROM evidence_logs WHERE id = %s;', (log_id,))
    record = cur.fetchone()
    cur.close()
    conn.close()

    if record:
        db_hash = record[0]
        file_name = record[1]
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file_name)

        if os.path.exists(file_path):
            current_hash = generate_file_hash(file_path)
            if current_hash == db_hash:
                verification_results[log_id] = "MATCH"
            else:
                verification_results[log_id] = "MISMATCH"
        else:
            verification_results[log_id] = "FILE_MISSING"

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)