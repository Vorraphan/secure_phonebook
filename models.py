from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# create a database object that we can use in app.py
db = SQLAlchemy()

# table for user accounts
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # relationship: one user can have many contacts
    contacts = db.relationship("Contact", backref="owner", cascade="all, delete-orphan")

# table for phonebook contacts
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    number = db.Column(db.String(64), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
