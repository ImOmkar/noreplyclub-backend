from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB = "db.sqlite3"

def init_db():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT,
        role TEXT,
        rounds INTEGER,
        stage TEXT,
        story TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

init_db()



# APIs
@app.route("/report", methods=["POST"])
def create_report():
    data = request.json

    company = (data.get("company") or "").strip()
    role = (data.get("role") or "").strip()
    rounds = data.get("rounds")
    stage = (data.get("stage") or "").strip()
    story = (data.get("story") or "").strip()

    # ❌ Validation
    if not company or not role or not rounds or not stage or not story:
        return jsonify({"error": "All fields are required"}), 400

    if len(story) > 300:
        return jsonify({"error": "Story too long (max 300 chars)"}), 400

    if not str(rounds).isdigit() or int(rounds) <= 0:
        return jsonify({"error": "Invalid rounds"}), 400

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO reports (company, role, rounds, stage, story)
        VALUES (?, ?, ?, ?, ?)
    """, (company, role, int(rounds), stage, story))

    # 🔥 get inserted id
    report_id = cursor.lastrowid

    conn.commit()
    conn.close()

    # ✅ RETURN CREATED OBJECT
    return jsonify({
        "id": report_id,
        "company": company,
        "role": role,
        "rounds": int(rounds),
        "stage": stage,
        "story": story
    })

# @app.route("/reports", methods=["GET"])
# def get_reports():
#     conn = sqlite3.connect(DB)
#     cursor = conn.cursor()

#     cursor.execute("SELECT company, role, rounds, stage, story FROM reports ORDER BY id DESC")
#     rows = cursor.fetchall()

#     conn.close()

#     reports = []
#     for r in rows:
#         reports.append({
#             "company": r[0],
#             "role": r[1],
#             "rounds": r[2],
#             "stage": r[3],
#             "story": r[4],
#         })

#     return jsonify(reports)


@app.route("/reports", methods=["GET"])
def get_reports():
    limit = int(request.args.get("limit", 5))
    offset = int(request.args.get("offset", 0))

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    # 🔥 total count
    cursor.execute("SELECT COUNT(*) FROM reports")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT id, company, role, rounds, stage, story
        FROM reports
        ORDER BY id DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))

    rows = cursor.fetchall()
    conn.close()

    reports = []
    for r in rows:
        reports.append({
            "id": r[0],
            "company": r[1],
            "role": r[2],
            "rounds": r[3],
            "stage": r[4],
            "story": r[5],
        })

    return jsonify({
        "data": reports,
        "total": total
    })


@app.route("/stats", methods=["GET"])
def get_stats():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM reports")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM reports WHERE stage='Final'")
    final = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM reports WHERE stage='Offer'")
    offer = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "total": total,
        "final_percent": int((final / total) * 100) if total else 0,
        "offer_percent": int((offer / total) * 100) if total else 0
    })

    

if __name__ == "__main__":
    app.run()