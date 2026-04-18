# Compresso - Modern File Compression

Compresso is a production-ready web application for compressing and decompressing files using the Huffman Coding algorithm, implemented from scratch in Python.

## Core Features
- **Binary-Safe Compression**: Works with text, images, and any other file type.
- **Modern UI**: Clean, minimal, SaaS-like interface with drag-and-drop support.
- **Real-time Analytics**: Visual compression statistics using Chart.js.
- **OOP Architecture**: Built with the Strategy Pattern for extensibility.
- **Safe Handling**: Uses secure file naming and structured storage.

## Technology Stack
- **Backend**: Python 3.x, Flask
- **Frontend**: HTML5, Vanilla CSS3, JavaScript (ES6)
- **Charts**: Chart.js (CDN)

## Directory Structure
```text
/app
  /core         - Compression logic & engines
  /static       - CSS & JS assets
  /templates    - HTML templates
  /uploads      - Temporary file uploads
  /processed    - Final processed files
test_core.py    - Algorithm verification script
app.py          - Entry point
requirements.txt
```

## Setup & Run Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app/app.py
   ```

3. **Access the App**:
   Open your browser and navigate to `http://127.0.0.1:5000`.

## Verification Scripts
You can run the core algorithm test independently to verify the Huffman implementation:
```bash
python test_core.py
```
