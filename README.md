# Low-Bandwidth Image Preview Tool

A lightweight web tool to preview images as ASCII art, optimized for **low-bandwidth scenarios**. 
Ideal for quick previews, sharing images in text-based systems, or remote viewing without large file transfers.

---

## Features
- Upload multiple images at once
- Live preview of ASCII representations
- Adjustable width for optimal resolution
- Download individual ASCII files or all as a ZIP
- Copy ASCII directly to clipboard
- Dark mode interface for comfortable viewing

---

## Tech Stack
- **Python 3**
- **Flask** – Web framework
- **Pillow (PIL)** – Image processing
- **SQLite** – Optional logging of processed files

---

## How It Works
1. Upload images via the web interface.
2. Images are converted into ASCII for low-bandwidth preview.
3. Download individual ASCII files or batch as a ZIP.
4. Copy ASCII text to clipboard for quick sharing.

---

## How to Run Locally
```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/low-bandwidth-image-preview.git
cd low-bandwidth-image-preview

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python3 app.py

# Open in your browser
http://127.0.0.1:5000
