from flask import Flask, request, jsonify, render_template
from flask_migrate import Migrate
from models import db, Product, Serial, VerificationLog
from utils import generate_serial
from datetime import datetime

app = Flask(__name__)
app.config.from_object("config.Config")

db.init_app(app)
migrate = Migrate(app, db)

# صفحه اصلی (فرم HTML)
@app.route("/")
def index():
    return render_template("index.html")

# تولید سریال جدید (تست)
@app.route("/admin/generate", methods=["POST"])
def generate():
    batch = request.json.get("batch", "BATCH1")
    count = int(request.json.get("count", 5))
    serials = []
    for _ in range(count):
        code = generate_serial(batch)
        s = Serial(serial_code=code, batch_id=batch)
        db.session.add(s)
        serials.append(code)
    db.session.commit()
    return jsonify({"generated": serials})

# اعتبارسنجی سریال
@app.route("/verify", methods=["POST"])
def verify():
    code = request.json.get("code")
    phone = request.json.get("phone")
    ip = request.remote_addr
    ua = request.headers.get("User-Agent")

    s = Serial.query.filter_by(serial_code=code).first()
    if not s:
        log = VerificationLog(serial_id=None, phone=phone, ip=ip,
                              result="invalid", message="کد پیدا نشد", user_agent=ua)
        db.session.add(log)
        db.session.commit()
        return jsonify({"result": "invalid", "message": "کد پیدا نشد"})

    if s.status == "revoked":
        msg = "کد باطل شده است"
        res = "revoked"
    elif s.status == "expired":
        msg = "کد منقضی شده است"
        res = "expired"
    elif s.status == "used":
        msg = f"کد قبلا استفاده شده (در تاریخ {s.used_at})"
        res = "already_used"
    else:
        s.status = "used"
        s.used_at = datetime.utcnow()
        s.used_by_phone = phone
        s.used_by_ip = ip
        msg = "محصول اصیل است ✅"
        res = "valid"
    # ذخیره لاگ
    log = VerificationLog(serial_id=s.id, phone=phone, ip=ip,
                          result=res, message=msg, user_agent=ua)
    db.session.add(log)
    db.session.commit()
    return jsonify({"result": res, "message": msg})
