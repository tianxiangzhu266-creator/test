import os
from datetime import datetime
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
ALLOWED_EXTENSIONS = {"txt", "pdf", "png", "jpg", "jpeg", "gif", "zip", "doc", "docx", "xls", "xlsx", "ppt", "pptx"}
MAX_CONTENT_LENGTH = 25 * 1024 * 1024

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["SECRET_KEY"] = os.environ.get("FILESHARE_SECRET", "dev-secret")


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_uploaded_files():
    files = []
    for path in sorted(UPLOAD_DIR.iterdir()):
        if path.is_file():
            stat = path.stat()
            files.append(
                {
                    "name": path.name,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime),
                }
            )
    return files


@app.route("/")
def index():
    files = get_uploaded_files()
    return render_template("index.html", files=files, max_size=MAX_CONTENT_LENGTH)


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        flash("没有找到需要上传的文件。", "error")
        return redirect(url_for("index"))

    file = request.files["file"]
    if file.filename == "":
        flash("请选择文件后再上传。", "error")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("文件类型不支持，请选择常见办公或图片格式。", "error")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    target = UPLOAD_DIR / filename
    file.save(target)
    flash(f"文件 {filename} 上传成功。", "success")
    return redirect(url_for("index"))


@app.route("/download/<path:filename>")
def download_file(filename: str):
    safe_name = secure_filename(filename)
    if safe_name != filename:
        abort(404)
    return send_from_directory(UPLOAD_DIR, filename, as_attachment=True)


@app.route("/delete/<path:filename>", methods=["POST"])
def delete_file(filename: str):
    safe_name = secure_filename(filename)
    if safe_name != filename:
        abort(404)
    target = UPLOAD_DIR / filename
    if target.exists():
        target.unlink()
        flash(f"文件 {filename} 已删除。", "success")
    else:
        flash("文件不存在或已被删除。", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    UPLOAD_DIR.mkdir(exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)
