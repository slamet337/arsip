import os
import secrets
from datetime import datetime
from functools import wraps
import pymysql
from flask import (
    Flask, render_template, request, redirect, 
    url_for, session, flash, send_from_directory, abort
)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_mysql_ubah_ini'

# --- KONFIGURASI MYSQL ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',          # Sesuaikan dengan user MySQL Anda
    'password': '',          # Sesuaikan dengan password MySQL Anda
    'database': 'db_arsip_dokumen',
    'cursorclass': pymysql.cursors.DictCursor
}

# --- KONFIGURASI UPLOAD ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'png', 'jpg', 'jpeg', 'txt'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Maksimal 16 MB
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- KONEKSI DATABASE & SEED ADMIN ---
def get_db():
    return pymysql.connect(**DB_CONFIG)

_schema_initialized = False

def init_schema():
    global _schema_initialized
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SHOW COLUMNS FROM documents LIKE 'share_token'")
            if not cursor.fetchone():
                cursor.execute(
                    "ALTER TABLE documents ADD COLUMN share_token VARCHAR(64) NULL UNIQUE AFTER filename"
                )

            cursor.execute("SELECT id FROM documents WHERE share_token IS NULL OR share_token = ''")
            rows = cursor.fetchall()
            for row in rows:
                token = secrets.token_urlsafe(16)
                cursor.execute(
                    "UPDATE documents SET share_token = %s WHERE id = %s",
                    (token, row['id'])
                )
        conn.commit()
        _schema_initialized = True
    finally:
        conn.close()

@app.before_request
def ensure_schema():
    if not _schema_initialized:
        init_schema()

def seed_admin():
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE username = 'admin'")
            if not cursor.fetchone():
                hashed_pw = generate_password_hash('admin123')
                cursor.execute(
                    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    ('admin', hashed_pw, 'admin')
                )
        conn.commit()
    finally:
        conn.close()

# --- HELPER & DECORATORS ---
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def format_size(bytes_size):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Akses ditolak! Halaman ini khusus Admin.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# --- ROUTES AUTH ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cursor.fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            flash('Username atau password salah!', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout.', 'info')
    return redirect(url_for('login'))

# --- ROUTES DOKUMEN ---
@app.route('/')
@login_required
def index():
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            if session['role'] == 'admin':
                # Admin melihat semua dokumen beserta nama pengunggahnya
                sql = """
                    SELECT d.*, u.username AS uploader 
                    FROM documents d 
                    JOIN users u ON d.user_id = u.id 
                    ORDER BY d.id DESC
                """
                cursor.execute(sql)
            else:
                # User biasa hanya melihat dokumen miliknya sendiri
                sql = """
                    SELECT d.*, u.username AS uploader 
                    FROM documents d 
                    JOIN users u ON d.user_id = u.id 
                    WHERE d.user_id = %s 
                    ORDER BY d.id DESC
                """
                cursor.execute(sql, (session['user_id'],))
            documents = cursor.fetchall()
    finally:
        conn.close()

    return render_template('index.html', documents=documents)

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash('Tidak ada file yang dikirim.', 'danger')
        return redirect(url_for('index'))

    file = request.files['file']
    title = request.form.get('title', '').strip()

    if file.filename == '':
        flash('Belum ada file yang dipilih.', 'warning')
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        original_name = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S_')
        saved_filename = timestamp + original_name
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
        file.save(filepath)

        file_ext = original_name.rsplit('.', 1)[1].upper()
        file_size = format_size(os.path.getsize(filepath))
        doc_title = title if title else original_name
        share_token = secrets.token_urlsafe(16)
        uploaded_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        conn = get_db()
        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO documents (title, filename, share_token, file_type, file_size, user_id, uploaded_at) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (doc_title, saved_filename, share_token, file_ext, file_size, session['user_id'], uploaded_at))
            conn.commit()
        finally:
            conn.close()

        flash('Dokumen berhasil diunggah!', 'success')
    else:
        flash('Format file tidak diizinkan!', 'danger')

    return redirect(url_for('index'))

@app.route('/view/<filename>')
@login_required
def view_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=False)

@app.route('/share/<token>')
def share_file(token):
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT filename FROM documents WHERE share_token = %s", (token,))
            doc = cursor.fetchone()
    finally:
        conn.close()

    if not doc:
        abort(404)

    return send_from_directory(app.config['UPLOAD_FOLDER'], doc['filename'], as_attachment=False)

@app.route('/download/<filename>')
@login_required
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

@app.route('/delete/<int:doc_id>', methods=['POST'])
@login_required
def delete_file(doc_id):
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM documents WHERE id = %s", (doc_id,))
            doc = cursor.fetchone()

            if not doc:
                flash('Dokumen tidak ditemukan.', 'danger')
                return redirect(url_for('index'))

            # Validasi kepemilikan: hanya Admin atau pemilik dokumen yang boleh menghapus
            if session['role'] != 'admin' and doc['user_id'] != session['user_id']:
                flash('Anda tidak memiliki izin menghapus dokumen ini!', 'danger')
                return redirect(url_for('index'))

            filepath = os.path.join(app.config['UPLOAD_FOLDER'], doc['filename'])
            if os.path.exists(filepath):
                os.remove(filepath)

            cursor.execute("DELETE FROM documents WHERE id = %s", (doc_id,))
        conn.commit()
        flash('Dokumen berhasil dihapus.', 'success')
    finally:
        conn.close()

    return redirect(url_for('index'))

# --- ROUTES KELOLA USER (KHUSUS ADMIN) ---
@app.route('/users', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_users():
    conn = get_db()
    try:
        if request.method == 'POST':
            username = request.form['username'].strip()
            password = request.form['password']
            role = request.form['role']

            if role not in ['admin', 'user']:
                role = 'user'

            hashed_pw = generate_password_hash(password)
            try:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                        (username, hashed_pw, role)
                    )
                conn.commit()
                flash(f'User "{username}" berhasil ditambahkan!', 'success')
            except pymysql.err.IntegrityError:
                flash(f'Username "{username}" sudah digunakan!', 'danger')

            return redirect(url_for('manage_users'))

        with conn.cursor() as cursor:
            cursor.execute("SELECT id, username, role, created_at FROM users ORDER BY id ASC")
            users = cursor.fetchall()
    finally:
        conn.close()

    return render_template('users.html', users=users)

@app.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == session['user_id']:
        flash('Anda tidak dapat menghapus akun Anda sendiri yang sedang login.', 'warning')
        return redirect(url_for('manage_users'))

    conn = get_db()
    try:
        with conn.cursor() as cursor:
            # Hapus fisik file milik user sebelum user dihapus dari DB
            cursor.execute("SELECT filename FROM documents WHERE user_id = %s", (user_id,))
            user_docs = cursor.fetchall()
            for d in user_docs:
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], d['filename'])
                if os.path.exists(filepath):
                    os.remove(filepath)

            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        flash('User dan seluruh dokumennya berhasil dihapus.', 'success')
    finally:
        conn.close()

    return redirect(url_for('manage_users'))

if __name__ == '__main__':
    seed_admin()
    init_schema()
    app.run(debug=True, port=5000)