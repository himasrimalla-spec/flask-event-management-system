from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    name     = db.Column(db.String(100), nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role     = db.Column(db.String(20), default='attendee')  # attendee / organizer / admin
    registrations = db.relationship('Registration', backref='user', lazy=True)

class Event(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(150), nullable=False)
    description  = db.Column(db.Text, nullable=False)
    category     = db.Column(db.String(50))
    capacity     = db.Column(db.Integer, default=100)
    seats_left   = db.Column(db.Integer, default=100)
    event_date   = db.Column(db.DateTime, nullable=False)
    is_open      = db.Column(db.Boolean, default=True)
    organizer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    registrations = db.relationship('Registration', backref='event', lazy=True)

class Registration(db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    event_id      = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    ticket_id     = db.Column(db.String(20), unique=True, nullable=False)
    qr_code       = db.Column(db.String(100))
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)