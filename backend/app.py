import os
import sqlite3
import pandas as pd
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS, cross_origin

# ================== APP ==================
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# ================== DATABASE ==================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "database.db")

def get_db():
    return sqlite3.connect(DB)

# ================== PL1 – QUAN SÁT ==================
@app.route("/pl1", methods=["POST"])
@cross_origin()
def save_pl1():
    data = request.json
    db = get_db()
    db.execute("""
        INSERT INTO pl1(time, area, species, quantity, note)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data.get("time"),
        data.get("area"),
        data.get("species"),
        data.get("quantity"),
        data.get("note")
    ))
    db.commit()
    db.close()
    return jsonify({"status": "pl1 saved"})

@app.route("/pl1", methods=["GET"])
@cross_origin()
def get_pl1():
    db = get_db()
    rows = db.execute("SELECT * FROM pl1 ORDER BY id DESC").fetchall()
    db.close()
    return jsonify(rows)

@app.route("/pl1/<int:id>", methods=["DELETE"])
@cross_origin()
def delete_pl1(id):
    db = get_db()
    db.execute("DELETE FROM pl1 WHERE id=?", (id,))
    db.commit()
    db.close()
    return jsonify({"status": "pl1 deleted"})

# ================== PL2 – TỔ CHIM ==================
@app.route("/pl2", methods=["POST"])
@cross_origin()
def save_pl2():
    data = request.json
    db = get_db()
    db.execute("""
        INSERT INTO pl2(area, location, species, status, note, time)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data.get("area"),
        data.get("location"),
        data.get("species"),
        data.get("status"),
        data.get("note"),
        data.get("time")
    ))
    db.commit()
    db.close()
    return jsonify({"status": "pl2 saved"})

@app.route("/pl2", methods=["GET"])
@cross_origin()
def get_pl2():
    db = get_db()
    rows = db.execute("SELECT * FROM pl2 ORDER BY id DESC").fetchall()
    db.close()
    return jsonify(rows)

@app.route("/pl2/<int:id>", methods=["DELETE"])
@cross_origin()
def delete_pl2(id):
    db = get_db()
    db.execute("DELETE FROM pl2 WHERE id=?", (id,))
    db.commit()
    db.close()
    return jsonify({"status": "pl2 deleted"})

# ================== PL4 – BIỆN PHÁP ==================
@app.route("/pl4", methods=["POST"])
@cross_origin()
def save_pl4():
    data = request.json
    db = get_db()
    db.execute("""
        INSERT INTO pl4(pl1_id, measure, result, note, time)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data.get("pl1_id"),
        data.get("measure"),
        data.get("result"),
        data.get("note"),
        data.get("time")
    ))
    db.commit()
    db.close()
    return jsonify({"status": "pl4 saved"})

@app.route("/pl4", methods=["GET"])
@cross_origin()
def get_pl4():
    db = get_db()
    rows = db.execute("""
        SELECT pl4.id, pl1.id, pl1.time, pl4.measure, pl4.result, pl4.note
        FROM pl4
        LEFT JOIN pl1 ON pl4.pl1_id = pl1.id
        ORDER BY pl4.id DESC
    """).fetchall()
    db.close()
    return jsonify(rows)

@app.route("/pl4/<int:id>", methods=["DELETE"])
@cross_origin()
def delete_pl4(id):
    db = get_db()
    db.execute("DELETE FROM pl4 WHERE id=?", (id,))
    db.commit()
    db.close()
    return jsonify({"status": "pl4 deleted"})

# ================== PL5 – STRIKE REPORT (BỔ SUNG) ==================
@app.route("/pl5", methods=["POST"])
@cross_origin()
def save_pl5():
    data = request.json
    db = get_db()
    db.execute("""
        INSERT INTO pl5(
            flight, aircraft, phase,
            species, damage, action, note, time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("flight"),
        data.get("aircraft"),
        data.get("phase"),
        data.get("species"),
        data.get("damage"),
        data.get("action"),
        data.get("note"),
        data.get("time")
    ))
    db.commit()
    db.close()
    return jsonify({"status": "pl5 saved"})

@app.route("/pl5", methods=["GET"])
@cross_origin()
def get_pl5():
    db = get_db()
    rows = db.execute("SELECT * FROM pl5 ORDER BY id DESC").fetchall()
    db.close()
    return jsonify(rows)

@app.route("/pl5/<int:id>", methods=["DELETE"])
@cross_origin()
def delete_pl5(id):
    db = get_db()
    db.execute("DELETE FROM pl5 WHERE id=?", (id,))
    db.commit()
    db.close()
    return jsonify({"status": "pl5 deleted"})

# ================== DASHBOARD SUMMARY ==================
@app.route("/report/summary")
@cross_origin()
def report_summary():
    db = get_db()
    pl1 = db.execute("SELECT COUNT(*) FROM pl1").fetchone()[0]
    pl2 = db.execute("SELECT COUNT(*) FROM pl2").fetchone()[0]
    pl4 = db.execute("SELECT COUNT(*) FROM pl4").fetchone()[0]
    pl5 = db.execute("SELECT COUNT(*) FROM pl5").fetchone()[0]
    db.close()
    return jsonify({
        "pl1": pl1,
        "pl2": pl2,
        "pl4": pl4,
        "pl5": pl5
    })

# ================== EXPORT EXCEL (PL1 + PL2 + PL4 + PL5) ==================
@app.route("/export/report/excel")
@cross_origin()
def export_full_excel():
    db = get_db()

    df_pl1 = pd.read_sql("SELECT * FROM pl1", db)
    df_pl2 = pd.read_sql("SELECT * FROM pl2", db)
    df_pl4 = pd.read_sql("""
        SELECT pl4.id, pl1.time, pl4.measure, pl4.result, pl4.note
        FROM pl4
        LEFT JOIN pl1 ON pl4.pl1_id = pl1.id
    """, db)
    df_pl5 = pd.read_sql("SELECT * FROM pl5", db)

    db.close()

    file_path = "WSMS_Report.xlsx"
    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        df_pl1.to_excel(writer, sheet_name="PL1_QuanSat", index=False)
        df_pl2.to_excel(writer, sheet_name="PL2_ToChim", index=False)
        df_pl4.to_excel(writer, sheet_name="PL4_BienPhap", index=False)
        df_pl5.to_excel(writer, sheet_name="PL5_SuCoVaCham", index=False)

    return send_file(
        file_path,
        as_attachment=True,
        download_name="WSMS_BaoCaoTongHop.xlsx"
    )

# ================== RUN ==================
if __name__ == "__main__":
    print("BACKEND WSMS FINAL STARTED")
    app.run(port=5001, debug=True)
