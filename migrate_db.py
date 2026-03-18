from app import app
from models import db
from sqlalchemy import text

with app.app_context():
    # Try to add user_id column to emails table if it doesn't exist
    try:
        db.session.execute(text("ALTER TABLE emails ADD COLUMN user_id INTEGER REFERENCES users(id)"))
        db.session.commit()
    except Exception as e:
        db.session.rollback()

    # Add creator_ip column if it doesn't exist
    try:
        db.session.execute(text("ALTER TABLE emails ADD COLUMN creator_ip VARCHAR(45)"))
        db.session.commit()
    except Exception as e:
        db.session.rollback()

    # Add creator_ua column if it doesn't exist
    try:
        db.session.execute(text("ALTER TABLE emails ADD COLUMN creator_ua VARCHAR(255)"))
        db.session.commit()
    except Exception as e:
        db.session.rollback()

    # Try to rename password to password_hash if it exists
    # If using Neon/Postgres, column renaming is straightforward
    try:
        db.session.execute(text("ALTER TABLE users RENAME COLUMN password TO password_hash"))
        db.session.commit()
    except Exception as e:
        db.session.rollback()
