from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import uuid, os
from database import init_db, get_db
from ocr import extract_data

app = Flask(__name__)
init_db()

UPLOAD_FOLDER = "../uploads"
ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}
REQUIRED_DOCS = ["ID Proof", "Address Proof", "Photo"]
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/register", methods=["POST"])
def register():
    data = request.form
    if data["password"] != data["confirm"]:
        return jsonify({"error": "Passwords do not match"}), 400

    uid = str(uuid.uuid4())
    hashed = generate_password_hash(data["password"])

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users VALUES (?,?,?,?)",
            (uid, data["username"], data["email"], hashed)
        )
        conn.commit()
    except:
        return jsonify({"error": "User already exists"}), 400

    return jsonify({"message": "Registered successfully"})

@app.route("/login", methods=["POST"])
def login():
    data = request.form
    cur = get_db().cursor()
    cur.execute("SELECT id, password FROM users WHERE username=?", (data["username"],))
    row = cur.fetchone()

    if not row or not check_password_hash(row[1], data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({"user_id": row[0]})

@app.route("/status/<user_id>")
def status(user_id):
    cur = get_db().cursor()
    cur.execute("SELECT doc_type, status FROM documents WHERE user_id=?", (user_id,))
    uploaded = dict(cur.fetchall())

    docs = []
    for d in REQUIRED_DOCS:
        docs.append({"doc": d, "status": uploaded.get(d, "PENDING")})

    percent = int((len(uploaded) / len(REQUIRED_DOCS)) * 100)
    return jsonify({"documents": docs, "percent": percent})

@app.route("/upload", methods=["POST"])
def upload():
    user_id = request.form["user_id"]
    doc_type = request.form["doc_type"]
    file = request.files["file"]

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    file.save(os.path.join(UPLOAD_FOLDER, filename))

    extracted = extract_data(doc_type)

    conn = get_db()
    conn.execute("""INSERT OR REPLACE INTO documents
        VALUES (?,?,?,?,?,?)""" ,
        (user_id, doc_type, filename, "VERIFIED",
         extracted["name"], extracted["id"]))
    conn.commit()

    return jsonify(extracted)

@app.route("/preview/<user_id>/<doc>")
def preview(user_id, doc):
    cur = get_db().cursor()
    cur.execute("""SELECT extracted_name, extracted_id
        FROM documents WHERE user_id=? AND doc_type=?""" ,
        (user_id, doc))
    r = cur.fetchone()
    return jsonify({"name": r[0], "id": r[1]})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
