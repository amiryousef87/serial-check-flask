from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(64), unique=True)
    name = db.Column(db.String(255), nullable=False)

class Serial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    serial_code = db.Column(db.String(64), unique=True, nullable=False)
    batch_id = db.Column(db.String(64))
    status = db.Column(db.String(16), default="active")  # active, used, revoked, expired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    used_at = db.Column(db.DateTime)
    used_by_phone = db.Column(db.String(32))
    used_by_ip = db.Column(db.String(64))

class VerificationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    serial_id = db.Column(db.Integer, db.ForeignKey("serial.id"), nullable=True)
    phone = db.Column(db.String(32))
    ip = db.Column(db.String(64))
    result = db.Column(db.String(32))   # valid, invalid, already_used, revoked
    message = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_agent = db.Column(db.String(255))
