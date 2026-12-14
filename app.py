from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

UPLOAD_FOLDER = "/data/uploads"
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "doc", "docx"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return render_template(
            "index.html",
            message="No file selected."
        )

    file = request.files["file"]

    if file.filename == "":
        return render_template(
            "index.html",
            message="No file selected."
        )

    if not allowed_file(file.filename):
        return render_template(
            "index.html",
            message="File type not allowed."
        )

    filename = secure_filename(file.filename)
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(filepath)

    return render_template(
        "index.html",
        message=f"File uploaded successfully: {filename}"
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)