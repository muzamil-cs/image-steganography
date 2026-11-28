"""
app.py
Flask backend for the Image Steganography web app.
Two routes/features: Encode a message into an image, and Decode a message from one.
"""

import os
import uuid
from flask import Flask, render_template, request, send_file, flash, redirect, url_for

from stego import encode_message, decode_message, get_capacity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"png", "bmp", "jpg", "jpeg"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload limit
app.secret_key = "dev-secret-key-change-me"  # only needed for flash messages


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/encode", methods=["GET", "POST"])
def encode():
    if request.method == "GET":
        return render_template("encode.html")

    image_file = request.files.get("image")
    message = request.form.get("message", "")

    if not image_file or image_file.filename == "":
        flash("Please choose an image to hide your message in.")
        return redirect(url_for("encode"))

    if not allowed_file(image_file.filename):
        flash("Unsupported file type. Please upload a PNG, BMP, or JPG image.")
        return redirect(url_for("encode"))

    if not message.strip():
        flash("Please enter a message to hide.")
        return redirect(url_for("encode"))

    unique_id = uuid.uuid4().hex[:8]
    input_path = os.path.join(app.config["UPLOAD_FOLDER"], f"in_{unique_id}.png")
    output_filename = f"stego_{unique_id}.png"
    output_path = os.path.join(app.config["UPLOAD_FOLDER"], output_filename)

    image_file.save(input_path)

    try:
        encode_message(input_path, message, output_path)
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("encode"))
    finally:
        if os.path.exists(input_path):
            os.remove(input_path)

    return render_template(
        "encode.html",
        success=True,
        download_name=output_filename,
    )


@app.route("/decode", methods=["GET", "POST"])
def decode():
    if request.method == "GET":
        return render_template("decode.html")

    image_file = request.files.get("image")

    if not image_file or image_file.filename == "":
        flash("Please choose a steganographic image to decode.")
        return redirect(url_for("decode"))

    if not allowed_file(image_file.filename):
        flash("Unsupported file type. Please upload a PNG, BMP, or JPG image.")
        return redirect(url_for("decode"))

    unique_id = uuid.uuid4().hex[:8]
    input_path = os.path.join(app.config["UPLOAD_FOLDER"], f"decode_{unique_id}.png")
    image_file.save(input_path)

    try:
        hidden_message = decode_message(input_path)
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("decode"))
    finally:
        if os.path.exists(input_path):
            os.remove(input_path)

    return render_template("decode.html", hidden_message=hidden_message)


@app.route("/download/<filename>")
def download(filename):
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if not os.path.exists(file_path):
        flash("File not found or already removed.")
        return redirect(url_for("encode"))
    return send_file(file_path, as_attachment=True, download_name="secret_image.png")


if __name__ == "__main__":
    app.run(debug=True)
