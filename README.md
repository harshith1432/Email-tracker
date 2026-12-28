# AI Email Generator & Real-Time Tracker 📧🤖

[![CI](https://github.com/harshith1432/Email-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/Email-tracker/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

A powerful, modern web application that uses AI to generate professional emails and tracks them in real-time with advanced analytics. Features a premium Glassmorphism UI and secure multi-user authentication.

## ✨ Features

- **AI-Powered Email Generation**: Uses Mistral-7B (via Hugging Face) to draft high-quality emails based on name, purpose, and tone.
- **Real-Time Tracking**: Get notified the second your receiver opens the email.
- **Premium Dashboard**: 
  - **Live Polling**: Analytics update every 5 seconds without a page refresh.
  - **Localized Time**: Every tracking event is translated to your local timezone.
  - **History Modal**: View full open history and original email content.
- **Self-Open Protection**: Advanced IP + User-Agent filtering ignores sender's actions during composition (10-minute guard window).
- **Secure Authentication**: Encrypted password storage and session management via Flask-Login.
- **Glassmorphism Design**: ultra-modern, responsive UI with smooth animations and dark mode aesthetics.

## 🛠️ Technology Stack

- **Backend**: Python (Flask, SQLAlchemy)
- **Frontend**: Vanilla JS (ES6+), Chart.js, HTML5/CSS3 (Glassmorphism)
- **Database**: Neon Postgres
- **AI**: Hugging Face Inference API
- **Deployment**: Integrated with Cloudflare Tunnel (via BASE_URL)

## 🚀 Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/harshith1432/Email-tracker.git
   cd Email-tracker
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=your_postgres_url
   HUGGINGFACE_API_KEY=your_api_key
   FLASK_SECRET_KEY=your_secret_key
   BASE_URL=your_public_app_url
   ```

5. **Initialize the database**:
   ```bash
   python migrate_db.py
   ```

6. **Run the application**:
   ```bash
   python app.py
   ```

## 📝 Usage

1. **Sign Up**: Create your secure account.
2. **Generate**: Provide the recipient's details and let the AI draft your message.
3. **Copy**: Click the copy button (this appends the invisible tracking pixel).
4. **Send**: Paste into Gmail/Outlook and send.
5. **Track**: Monitor the dashboard for real-time open notifications!

## 📄 License

This project is licensed under the [MIT License](LICENSE).
