from flask import Flask, render_template, request, send_file
from PIL import Image
import os
import sqlite3
import zipfile
from io import BytesIO

# ----------------- CONFIG -----------------
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
DB_FILE = 'ascii.db'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# Database initialization
with sqlite3.connect(DB_FILE) as conn:
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            ascii_file TEXT
        )
    ''')

# ----------------- HELPERS -----------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def image_to_ascii(image_path, width=100):
    img = Image.open(image_path)
    aspect_ratio = img.height / img.width
    new_height = int(aspect_ratio * width * 0.55)  # corrects height ratio
    img = img.resize((width, new_height))
    img = img.convert('L')  # grayscale

    chars = "@%#*+=-:. "
    pixels = img.getdata()
    new_pixels = [chars[pixel // 25] for pixel in pixels]
    ascii_str = ''.join(new_pixels)
    ascii_lines = [ascii_str[i:i+width] for i in range(0, len(ascii_str), width)]
    return '\n'.join(ascii_lines)

def save_ascii_file(ascii_text, output_path):
    with open(output_path, 'w') as f:
        f.write(ascii_text)

# ----------------- ROUTES -----------------
@app.route("/", methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        files = request.files.getlist('images')
        width = int(request.form.get('width', 100))
        results = []

        for file in files:
            if file and allowed_file(file.filename):
                filename = file.filename
                upload_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(upload_path)

                ascii_text = image_to_ascii(upload_path, width)
                ascii_filename = f"{os.path.splitext(filename)[0]}.txt"
                ascii_path = os.path.join(PROCESSED_FOLDER, ascii_filename)
                save_ascii_file(ascii_text, ascii_path)

                results.append({'file': ascii_filename, 'preview': ascii_text})

                # Save record in DB
                with sqlite3.connect(DB_FILE, timeout=10) as conn:
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO logs (filename, ascii_file) VALUES (?, ?)",
                        (filename, ascii_filename)
                    )

        return render_template("index.html", results=results)

    return render_template("index.html", results=None)

@app.route("/download/<filename>")
def download(filename):
    path = os.path.join(PROCESSED_FOLDER, filename)
    return send_file(path, as_attachment=True)

@app.route("/download_all")
def download_all():
    memory_file = BytesIO()
    with zipfile.ZipFile(memory_file, 'w') as zf:
        for file_name in os.listdir(PROCESSED_FOLDER):
            file_path = os.path.join(PROCESSED_FOLDER, file_name)
            zf.write(file_path, arcname=file_name)
    memory_file.seek(0)
    return send_file(
        memory_file,
        mimetype='application/zip',
        download_name='ascii_batch.zip',
        as_attachment=True
    )

if __name__ == "__main__":
    app.run(debug=True)
