from flask import Flask, render_template, request, redirect, url_for, send_file
from cryptography.fernet import Fernet
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
KEY_FILE = "secret.key"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Generate encryption key if it does not exist
if not os.path.exists(KEY_FILE):
    key = Fernet.generate_key()

    with open(KEY_FILE, "wb") as key_file:
        key_file.write(key)


# Load encryption key
with open(KEY_FILE, "rb") as key_file:
    key = key_file.read()

cipher = Fernet(key)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return "No file selected"

    file = request.files["file"]

    if file.filename == "":
        return "Please select a file"

    # Read file data
    file_data = file.read()

    # Encrypt file
    encrypted_data = cipher.encrypt(file_data)

    # Save encrypted file
    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename + ".encrypted"
    )

    with open(file_path, "wb") as f:
        f.write(encrypted_data)

    return redirect(url_for("show_files"))


@app.route("/files")
def show_files():

    files = os.listdir(UPLOAD_FOLDER)

    return render_template(
        "files.html",
        files=files
    )


@app.route("/download/<filename>")
def download(filename):

    file_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    # Read encrypted file
    with open(file_path, "rb") as f:
        encrypted_data = f.read()

    # Decrypt file
    decrypted_data = cipher.decrypt(encrypted_data)

    # Create temporary decrypted file
    original_name = filename.replace(
        ".encrypted",
        ""
    )

    temp_path = os.path.join(
        UPLOAD_FOLDER,
        "decrypted_" + original_name
    )

    with open(temp_path, "wb") as f:
        f.write(decrypted_data)

    return send_file(
        temp_path,
        as_attachment=True,
        download_name=original_name
    )


if __name__ == "__main__":
    app.run(debug=True)