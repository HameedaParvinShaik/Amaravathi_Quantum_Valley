from flask import Flask, render_template, request, redirect, url_for, abort
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import secrets

from qrng_core import generate_quantum_key

app = Flask(__name__)
db = []
counter = 1

# ---------------- RSA Keypair for Receiver ----------------
receiver_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
receiver_public_key = receiver_private_key.public_key()

# ---------------- Routes ----------------
@app.route("/")
def index():
    return render_template("index.html", db=db)

@app.route("/store_quantum", methods=["POST"])
def store_quantum():
    global counter
    msg = request.form["message"]
    password = request.form["password"]

    # 1. Generate QRNG session key
    session_key = generate_quantum_key()

    # 2. Encrypt message with Fernet
    cipher = Fernet(session_key)
    encrypted_msg = cipher.encrypt(msg.encode())

    # 3. Encrypt session key with receiver’s public key
    encrypted_session_key = receiver_public_key.encrypt(
        session_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # 4. Generate token for receiver
    auth_token = secrets.token_hex(8)

    entry = {
        "id": counter,
        "mode": "quantum",
        "data": encrypted_msg.decode(),
        "enc_key": encrypted_session_key,   # RSA-wrapped QRNG key
        "password": password,
        "token": auth_token
    }
    db.append(entry)
    msg_id = counter
    counter += 1

    return redirect(url_for("show_token", msg_id=msg_id))

@app.route("/show_token/<int:msg_id>")
def show_token(msg_id):
    for entry in db:
        if entry["id"] == msg_id:
            return render_template("token.html", token=entry["token"], msg_id=msg_id)
    abort(404)

@app.route("/decrypt/<int:msg_id>", methods=["POST"])
def decrypt(msg_id):
    auth_token = request.form.get("token")
    password = request.form.get("password")

    for entry in db:
        if entry["id"] == msg_id:
            if entry["token"] != auth_token:
                abort(403, "❌ Invalid token")
            if entry["password"] != password:
                abort(403, "❌ Invalid password")

            # 1. Decrypt QRNG session key with receiver’s private key
            session_key = receiver_private_key.decrypt(
                entry["enc_key"],
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            # 2. Use session key to decrypt message
            cipher = Fernet(session_key)
            plain = cipher.decrypt(entry["data"].encode()).decode()

            return render_template("decrypt.html", message=plain)

    return "Message not found."
    
if __name__ == "__main__":
    app.run(debug=True)
