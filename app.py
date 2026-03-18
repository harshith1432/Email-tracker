import os
import requests
import io
from flask import Flask, request, jsonify, render_template, send_file, make_response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from models import db, User, Email, EmailOpen
from datetime import datetime
import uuid

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'default_secret_key')

CORS(app)
db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create tables
with app.app_context():
    db.create_all()

# Hugging Face AI Integration
HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"
HF_API_URL = f"https://router.huggingface.co/hf-inference/v1/models/{HF_MODEL}"
HF_TOKEN = os.getenv('HUGGINGFACE_API_KEY')

def get_client_ip():
    # Handle proxy headers (like Cloudflare's X-Forwarded-For)
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr

def get_fallback_email(name, purpose, tone):
    subjects = {
        "formal": f"Formal Inquiry: {purpose}",
        "friendly": f"Quick check-in: {purpose}",
        "business": f"Discussion: {purpose}"
    }
    bodies = {
        "formal": f"Dear {name},\n\nI am writing to you regarding {purpose}.\n\nI would appreciate it if we could discuss this further at your earliest convenience.\n\nBest regards,\n[Your Name]",
        "friendly": f"Hi {name},\n\nHope you're having a great day! I just wanted to reach out about {purpose}.\n\nLet me know what you think when you have a chance.\n\nCheers,\n[Your Name]",
        "business": f"Hello {name},\n\nFollowing up on {purpose}.\n\nPlease let me know your thoughts on this by end of day.\n\nThanks,\n[Your Name]"
    }
    return subjects.get(tone, "Email Draft"), bodies.get(tone, "Best regards,\n[Your Name]")

def generate_email_ai(recipient_name, purpose, tone, key_points):
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    # Mistral Instruction format
    prompt = f"<s>[INST] Write a professional {tone} email to {recipient_name}. \nPurpose: {purpose} \nKey points: {key_points} \n\nIMPORTANT: Provide your response in exactly this format:\nSubject: [Email Subject]\nBody: [Email Body] [/INST]"
    
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 500, 
            "temperature": 0.7, 
            "return_full_text": False,
            "wait_for_model": True
        }
    }
    
    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=30)
        print(f"HF Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"HF Error Trace: {response.text}")
            if "loading" in response.text.lower() or "estimated_time" in response.text:
                return "Subject: Email Generation Pending", "The AI model is currently warming up on Hugging Face. Please wait 10 seconds and click Generate again."
            return get_fallback_email(recipient_name, purpose, tone)
        
        result = response.json()
        if not result or not isinstance(result, list):
            return get_fallback_email(recipient_name, purpose, tone)
            
        content = result[0].get('generated_text', '').strip()
    except Exception as e:
        print(f"AI error, using fallback: {e}")
        return get_fallback_email(recipient_name, purpose, tone)
    
    subject = "Professional Email"
    body = content
    
    if "Subject:" in content:
        parts = content.split("Body:", 1)
        if len(parts) == 2:
            subject = parts[0].replace("Subject:", "").strip()
            body = parts[1].strip()
        else:
            lines = content.split("\n", 1)
            subject = lines[0].replace("Subject:", "").strip()
            body = lines[1] if len(lines) > 1 else content

    return subject, body

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generator')
@login_required
def generator():
    return render_template('generator.html')

@app.route('/dashboard')
@login_required
def dashboard_page():
    return render_template('dashboard.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.form
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        
        if User.query.filter_by(email=email).first():
            return "Email already exists", 400
            
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return render_template('index.html', user=current_user)
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.form
        email = data.get('email')
        password = data.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            return render_template('index.html', user=current_user)
        return "Invalid credentials", 401
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return render_template('index.html')

@app.route('/generate-email', methods=['POST'])
@login_required
def generate_email():
    data = request.json
    recipient_name = data.get('recipient_name')
    recipient_email = data.get('recipient_email')
    purpose = data.get('purpose')
    tone = data.get('tone')
    key_points = data.get('key_points')
    
    subject, body = generate_email_ai(recipient_name, purpose, tone, key_points)
    
    tracking_id = str(uuid.uuid4())
    base_url = os.getenv('BASE_URL', request.host_url).rstrip('/')
    pixel_url = f"{base_url}/track/{tracking_id}"
    
    # The pixel will be appended by the frontend during copy to avoid self-tracking in preview
    pixel_tag = f'<img src="{pixel_url}" width="1" height="1" style="display:none;" />'
    
    new_email = Email(
        subject=subject,
        body=body + "\n" + pixel_tag, # Still store full version in DB
        recipient_email=recipient_email,
        tracking_id=tracking_id,
        user_id=current_user.id,
        creator_ip=get_client_ip(),
        creator_ua=request.user_agent.string
    )
    db.session.add(new_email)
    db.session.commit()
    
    return jsonify({
        "subject": subject,
        "body": body, # Return CLEAN body for preview
        "pixel_tag": pixel_tag,
        "tracking_id": tracking_id
    })

@app.route('/track/<tracking_id>')
def track(tracking_id):
    email = Email.query.filter_by(tracking_id=tracking_id).first()
    if email:
        # 1. Improved Self-Open Protection:
        # Ignore only if BOTH IP and User-Agent match AND it's within 10 minutes.
        # This allows different devices on the same Wi-Fi to be tracked.
        current_ip = get_client_ip()
        time_since_creation = (datetime.utcnow() - email.created_at).total_seconds()
        
        is_same_device = (current_ip == email.creator_ip and request.user_agent.string == email.creator_ua)
        
        if is_same_device and time_since_creation < 600:
            # Ignore self-open from original device within 10 minutes
            pass
        else:
            # 2. Prevent double-counting from SAME IP within 60 seconds
            last_open = EmailOpen.query.filter_by(email_id=email.id, ip_address=current_ip).order_by(EmailOpen.opened_at.desc()).first()
            
            should_log = True
            if last_open:
                time_diff = (datetime.utcnow() - last_open.opened_at).total_seconds()
                if time_diff < 60:
                    should_log = False
                    
            if should_log:
                new_open = EmailOpen(
                    email_id=email.id,
                    ip_address=current_ip,
                    user_agent=request.user_agent.string
                )
                db.session.add(new_open)
                db.session.commit()
    
    # Return 1x1 transparent pixel
    pixel_data = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
    return send_file(io.BytesIO(pixel_data), mimetype='image/gif')

@app.route('/dashboard-data')
@login_required
def dashboard_data():
    emails = Email.query.filter_by(user_id=current_user.id).order_by(Email.created_at.desc()).all()
    data = []
    for e in emails:
        opens = EmailOpen.query.filter_by(email_id=e.id).order_by(EmailOpen.opened_at.asc()).all()
        data.append({
            "subject": e.subject,
            "recipient": e.recipient_email,
            "total_opens": len(opens),
            "first_open": opens[0].opened_at.isoformat() if opens else None,
            "last_open": opens[-1].opened_at.isoformat() if opens else None,
            "history": [o.opened_at.isoformat() for o in opens],
            "body": e.body
        })
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True)
