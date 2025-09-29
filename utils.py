import os, hmac, hashlib, secrets

SECRET = os.environ.get("APP_SECRET", "super_secret_key")

def generate_serial(batch_id: str) -> str:
    rand = secrets.token_hex(4).upper()  # 8 chars
    payload = f"{batch_id}:{rand}"
    sig = hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    check = sig[:6].upper()
    return f"{batch_id}-{rand}-{check}"
