# Compresso 🚀
### Modern File Compression & Algorithm Visualization

**Compresso** is a high-performance web application designed for compressing and decompressing files using a custom **Huffman Coding** algorithm. Built with a focus on education and utility, it features a clean SaaS-like interface and a dedicated visual laboratory to understand the data science behind compression.

![Screenshot Placeholder](https://via.placeholder.com/800x400?text=Compresso+UI+Overview)

---

## ✨ Core Features

- **⚡ High-Efficiency Compression**: Binary-safe Huffman implementation that works on text, images, and binary data.
- **🎨 Algorithm Laboratory**: Interactive D3.js visualization of the Huffman Tree generation process.
- **📚 Educational Guide**: A dedicated "How it Works" page with step-by-step visuals for learning the algorithm.
- **🔐 User Management**: Secure authentication system with compressed file history tracking.
- **📊 Real-time Analytics**: Visual compression statistics and space-saving charts powered by Chart.js.
- **📱 Responsive UI**: A premium, dark-themed interface optimized for all devices.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, Flask
- **Database**: SQLite (via Flask-SQLAlchemy)
- **Authentication**: Flask-Login
- **Frontend**: ES6+ JavaScript, Vanilla CSS3, HTML5
- **Visualizations**: D3.js (Tree graphs), Chart.js (Analytics)
- **Server**: Gunicorn (Production-ready)

---

## 📂 Project Structure

```text
├── app/
│   ├── core/           # Huffman Algorithm logic & Strategy Pattern engines
│   ├── static/         # CSS design system & client-side scripts
│   ├── templates/      # Jinja2 HTML templates (Base, Index, Lab, Learn)
│   ├── app.py          # Main Flask application entry point
│   └── models.py       # Database schema for Users and History
├── Procfile            # Deployment configuration
├── requirements.txt    # Project dependencies
└── .gitignore          # standard python/env exclusions
```

---

## 🚀 Quick Start

### 1. Clone & Set Up
```bash
git clone https://github.com/Arunbhadouria/Compresso.git
cd Compresso
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the App
```bash
python app/app.py
```
Visit `http://127.0.0.1:5000` in your browser.

---

## 🌐 Deployment

This project is pre-configured for deployment on platforms like **Render**, **Railway**, or **Heroku**.

### Environment Variables
For production, ensure the following environment variables are set:
- `SECRET_KEY`: A random unique string for session security.
- `DATABASE_URL`: (Optional) External DB URI. Defaults to local SQLite.

### Production Execution
The app uses **Gunicorn** for production:
```bash
gunicorn --chdir app app:app
```

---

## 📄 License
Balanced under the MIT License. Feel free to use it for educational purposes!
