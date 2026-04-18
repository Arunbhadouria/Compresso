import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flask import Flask, render_template, request, send_from_directory, jsonify, redirect, url_for, flash
from core.controller import CompressionApp
from core.huffman import HuffmanTree
from models import db, User, FileRecord
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-key-for-local-dev')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Use environment variable for database URI, default to local SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "compresso.db")}')
if app.config['SQLALCHEMY_DATABASE_URI'].startswith("postgres://"):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
PROCESSED_FOLDER = os.path.join(BASE_DIR, 'processed')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

compression_app = CompressionApp(UPLOAD_FOLDER, PROCESSED_FOLDER)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return render_template('signup.html')
    
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "error": "Email already exists"}), 400
    
    new_user = User(email=email, password_hash=generate_password_hash(password))
    db.session.add(new_user)
    db.session.commit()
    
    login_user(new_user)
    return jsonify({"success": True})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
        
    data = request.json
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()
    
    if user and check_password_hash(user.password_hash, password):
        login_user(user)
        return jsonify({"success": True})
    
    return jsonify({"success": False, "error": "Invalid email or password"}), 401

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/user_status')
def user_status():
    if current_user.is_authenticated:
        return jsonify({
            "is_logged_in": True,
            "email": current_user.email
        })
    return jsonify({"is_logged_in": False})

@app.route('/history')
@login_required
def history():
    files = FileRecord.query.filter_by(user_id=current_user.id).order_by(FileRecord.timestamp.desc()).all()
    history_data = []
    for f in files:
        history_data.append({
            "filename": f.filename,
            "original_size": f.original_size,
            "compressed_size": f.compressed_size,
            "mode": f.mode,
            "timestamp": f.timestamp.strftime('%Y-%m-%d %H:%M'),
            "download_url": url_for('download', filename=f"{f.user_id}/{f.filename}")
        })
    return jsonify(history_data)

@app.route('/process', methods=['POST'])
def process():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file part"}), 400
    
    file = request.files['file']
    mode = request.form.get('mode', 'compress')
    
    if file.filename == '':
        return jsonify({"success": False, "error": "No selected file"}), 400
    
    user_id = current_user.id if current_user.is_authenticated else None
    result = compression_app.process_request(file, mode, user_id)
    return jsonify(result)

@app.route('/download/<path:filename>')
def download(filename):
    # Security: check if user owns the file or if it's guest
    parts = filename.split('/')
    if len(parts) >= 2:
        owner_id = parts[0]
        if owner_id != 'guest':
            if not current_user.is_authenticated or str(current_user.id) != owner_id:
                return "Unauthorized", 403
    
    return send_from_directory(app.config['PROCESSED_FOLDER'], filename, as_attachment=True)

@app.route('/favicon.ico')
def favicon():
    return '', 204

@app.route('/api/visualize', methods=['POST'])
def visualize():
    text = ""
    if 'file' in request.files:
        file = request.files['file']
        if file.filename != '':
            try:
                # Read a portion if it's very large, but decode what we have
                text = file.read(50000).decode('utf-8', errors='ignore')
            except:
                return jsonify({"success": False, "error": "Could not read file as text"}), 400
    elif request.is_json and 'text' in request.json:
        text = request.json['text']
    
    if not text:
        return jsonify({"success": False, "error": "No text provided or invalid format"}), 400

    # Pre-process text to get byte frequencies
    frequencies = {}
    for char in text:
        byte = ord(char)
        frequencies[byte] = frequencies.get(byte, 0) + 1
    
    # Limit to top 20 most frequent characters for large inputs
    if len(frequencies) > 20:
        sorted_freqs = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)
        frequencies = dict(sorted_freqs[:20])
    
    tree = HuffmanTree()
    tree.build_from_frequencies(frequencies, capture_journal=True)
    
    return jsonify({
        "success": True,
        "journal": tree.journal,
        "codes": {chr(k): v for k, v in tree.codes.items()},
        "frequencies": {chr(k): v for k, v in frequencies.items()}
    })

@app.route('/lab')
def lab():
    return render_template('lab.html')

@app.route('/learn')
def learn():
    return render_template('learn.html')

if __name__ == '__main__':
    app.run(debug=True)
