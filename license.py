import firebase_admin
from firebase_admin import credentials, firestore
import uuid
import json
import os
import base64
import hmac
import hashlib
import socket
import sys
from datetime import datetime, timezone

SECRET_KEY = b"super-secret-salt-2024"

# ✅ Store license cache in a safe, writeable path (AppData)
CACHE_FILE = os.path.join(os.getenv("APPDATA"), "negosyosoft.lic")

def resource_path(relative_path):
    """Get absolute path for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def init_firebase():
    if not firebase_admin._apps:
        cred_path = resource_path("serviceAccountKey.json")
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)

def get_device_id():
    return str(uuid.getnode())

def is_connected():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except OSError:
        return False

def encrypt_payload(data: dict) -> str:
    raw_json = json.dumps(data, sort_keys=True).encode()
    hmac_hash = hmac.new(SECRET_KEY, raw_json, hashlib.sha256).digest()
    full_bytes = raw_json + b"::" + hmac_hash
    return base64.b64encode(full_bytes).decode()

def decrypt_payload(encoded: str):
    try:
        full_bytes = base64.b64decode(encoded.encode())
        raw_json, received_hmac = full_bytes.rsplit(b"::", 1)
        expected_hmac = hmac.new(SECRET_KEY, raw_json, hashlib.sha256).digest()
        if not hmac.compare_digest(received_hmac, expected_hmac):
            print("🚨 HMAC mismatch! Tampered file.")
            return None
        return json.loads(raw_json.decode())
    except Exception as e:
        print("🚨 Failed to decrypt cache:", e)
        return None

def save_cache(license_key, device_id, expires_on):
    payload = {
        "license_key": license_key,
        "device_id": device_id,
        "expires_on": expires_on
    }
    encoded = encrypt_payload(payload)
    with open(CACHE_FILE, "w") as f:
        f.write(encoded)

def load_cache():
    if not os.path.exists(CACHE_FILE):
        return None
    with open(CACHE_FILE, "r") as f:
        encoded = f.read().strip()
    return decrypt_payload(encoded)

def check_license_gui(license_key=None):
    try:
        init_firebase()
        db = firestore.client()
        device_id = get_device_id()

        if is_connected():
            if not license_key:
                cache = load_cache()
                if not cache:
                    return False, None
                license_key = cache["license_key"]

            doc_ref = db.collection("licenses").document(license_key)
            doc = doc_ref.get()
            if not doc.exists:
                return False, None

            data = doc.to_dict()
            if data.get("status") != "active":
                return False, None

            expires_on = data.get("expires_on")
            expires_dt = datetime.fromisoformat(expires_on.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)

            if now > expires_dt:
                return False, None

            # ✅ Allow rebind if `allow_reset` is True
            if not data.get("device_id"):
                doc_ref.update({"device_id": device_id})
                save_cache(license_key, device_id, expires_on)
                return True, expires_dt
            elif data.get("device_id") != device_id:
                if data.get("allow_reset") == True:
                    doc_ref.update({"device_id": device_id, "allow_reset": False})
                    save_cache(license_key, device_id, expires_on)
                    return True, expires_dt
                return False, None

            save_cache(license_key, device_id, expires_on)
            return True, expires_dt

        else:
            # 🔒 Offline fallback
            cache = load_cache()
            if not cache:
                return False, None
            if cache["device_id"] != device_id:
                return False, None
            expires_dt = datetime.fromisoformat(cache["expires_on"].replace("Z", "+00:00"))
            if datetime.now(timezone.utc) > expires_dt:
                return False, None
            return True, expires_dt

    except Exception as e:
        print("License check error:", e)
        return False, None
