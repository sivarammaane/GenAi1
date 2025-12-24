from flask import Flask, request, jsonify
import uuid
from database import init_db, get_db
from ocr import extract_data

app = Flask(__name__)
init_db()

REQUIRED_DOCS = ["ID Proof", "Address Proof", "Photo"]


# ---------------- HEALTH CHECK ----------------
@app.route("/")
def health():
    return jsonify({"status": "KYC Backend Running"})


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data or "name" not in data or "email" not in data:
        return jsonify({"error": "Name and email required"}), 400

    user_id = str(uuid.uuid4())

    conn = get_db()
    conn.execute(
        "INSERT OR IGNORE INTO users VALUES (?,?,?)",
        (user_id, data["name"], data["email"])
    )
    conn.commit()

    return jsonify({"user_id": user_id})


# ---------------- STATUS ----------------
@app.route("/status/<user_id>")
def status(user_id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT doc_type, status FROM documents WHERE user_id=?",
        (user_id,)
    )
    uploaded = dict(cur.fetchall())

    result = []
    for doc in REQUIRED_DOCS:
        result.append({
            "doc": doc,
            "status": uploaded.get(doc, "PENDING")
        })

    percent = int((len(uploaded) / len(REQUIRED_DOCS)) * 100)

    return jsonify({
        "documents": result,
        "percent": percent
    })


# ---------------- UPLOAD ----------------
@app.route("/upload", methods=["POST"])
def upload():
    data = request.get_json()

    if not data or "user_id" not in data or "doc_type" not in data:
        return jsonify({"error": "user_id and doc_type required"}), 400

    user_id = data["user_id"]
    doc_type = data["doc_type"].replace("_", " ")

    if doc_type not in REQUIRED_DOCS:
        return jsonify({"error": "Invalid document type"}), 400

    extracted = extract_data(doc_type)

    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO documents
        (user_id, doc_type, status, extracted_name, extracted_id)
        VALUES (?,?,?,?,?)
    """, (
        user_id,
        doc_type,
        "VERIFIED",
        extracted.get("name"),
        extracted.get("id")
    ))
    conn.commit()

    return jsonify({
        "doc_type": doc_type,
        "extracted": extracted
    })


# ---------------- PREVIEW ----------------
@app.route("/preview/<user_id>/<doc>")
def preview(user_id, doc):
    doc_type = doc.replace("_", " ")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT extracted_name, extracted_id
        FROM documents
        WHERE user_id=? AND doc_type=?
    """, (user_id, doc_type))

    row = cur.fetchone()

    if not row:
        return jsonify({"error": "Document not found"}), 404

    return jsonify({
        "name": row[0],
        "id": row[1]
    })


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(port=5000, debug=True)
