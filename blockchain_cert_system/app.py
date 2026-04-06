from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import os
import json
import hashlib
try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False
    print("⚠️  qrcode not installed. Run: pip install qrcode[pil]  (QR codes will use API fallback)")
from datetime import datetime
from functools import wraps
from database import get_db, init_db, hash_password, generate_certificate_id
from blockchain import get_blockchain

app = Flask(__name__)
app.secret_key = "blockchain_cert_secret_2024"

QR_FOLDER = os.path.join("static", "qrcodes")
os.makedirs(QR_FOLDER, exist_ok=True)

blockchain = get_blockchain()

# ─────────────────────────── DECORATORS ───────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first!", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def institution_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "institution_id" not in session:
            flash("Institution login required!", "warning")
            return redirect(url_for("institution_login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

# ─────────────────────────── HOME ───────────────────────────

@app.route("/")
def index():
    db = get_db()
    stats = {
        "institutions": db.execute("SELECT COUNT(*) as c FROM institutions").fetchone()["c"],
        "certificates": db.execute("SELECT COUNT(*) as c FROM certificates").fetchone()["c"],
        "students": db.execute("SELECT COUNT(*) as c FROM students").fetchone()["c"],
        "verifications": db.execute("SELECT COUNT(*) as c FROM verification_logs").fetchone()["c"],
        "blockchain_blocks": len(blockchain.chain),
        "chain_valid": blockchain.is_chain_valid()
    }
    db.close()
    return render_template("index.html", stats=stats)

# ─────────────────────────── INSTITUTION AUTH ───────────────────────────

@app.route("/institution/register", methods=["GET", "POST"])
def institution_register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = hash_password(request.form["password"])
        address = request.form.get("address", "")
        phone = request.form.get("phone", "")
        db = get_db()
        try:
            db.execute(
                "INSERT INTO institutions (name, email, password, address, phone) VALUES (?,?,?,?,?)",
                (name, email, password, address, phone)
            )
            db.commit()
            flash("✅ Institution registered successfully! Please login.", "success")
            return redirect(url_for("institution_login"))
        except Exception as e:
            flash(f"❌ Email already exists: {str(e)}", "danger")
        finally:
            db.close()
    return render_template("institution_register.html")

@app.route("/institution/login", methods=["GET", "POST"])
def institution_login():
    if request.method == "POST":
        email = request.form["email"]
        password = hash_password(request.form["password"])
        db = get_db()
        inst = db.execute(
            "SELECT * FROM institutions WHERE email=? AND password=?", (email, password)
        ).fetchone()
        db.close()
        if inst:
            session["institution_id"] = inst["id"]
            session["institution_name"] = inst["name"]
            session["role"] = "institution"
            flash(f"Welcome, {inst['name']}!", "success")
            return redirect(url_for("institution_dashboard"))
        flash("❌ Invalid credentials!", "danger")
    return render_template("institution_login.html")

@app.route("/institution/dashboard")
@institution_required
def institution_dashboard():
    db = get_db()
    inst_id = session["institution_id"]
    certs = db.execute(
        "SELECT * FROM certificates WHERE institution_id=? ORDER BY issued_at DESC",
        (inst_id,)
    ).fetchall()
    stats = {
        "total": len(certs),
        "active": sum(1 for c in certs if c["status"] == "active"),
        "revoked": sum(1 for c in certs if c["status"] == "revoked")
    }
    db.close()
    return render_template("institution_dashboard.html", certificates=certs, stats=stats)

# ─────────────────────────── ISSUE CERTIFICATE ───────────────────────────

@app.route("/institution/issue", methods=["GET", "POST"])
@institution_required
def issue_certificate():
    if request.method == "POST":
        student_name = request.form["student_name"]
        student_email = request.form["student_email"]
        student_id = request.form["student_id"]
        degree = request.form["degree"]
        major = request.form["major"]
        graduation_date = request.form["graduation_date"]
        gpa = request.form.get("gpa", "")
        honors = request.form.get("honors", "")

        inst_id = session["institution_id"]
        inst_name = session["institution_name"]

        # Generate unique certificate ID
        cert_id = generate_certificate_id(student_id, inst_id, degree)

        # Prepare blockchain data
        from datetime import datetime
        cert_data = {
            "type": "certificate",
            "certificate_id": cert_id,
            "student_name": student_name,
            "student_email": student_email,
            "student_id": student_id,
            "institution_id": inst_id,
            "institution_name": inst_name,
            "degree": degree,
            "major": major,
            "graduation_date": graduation_date,
            "gpa": gpa,
            "honors": honors,
            "issued_at": str(datetime.now()),
            "status": "active"
        }

        # Add to blockchain
        block_hash = blockchain.add_certificate(cert_data)
        block_index = len(blockchain.chain) - 1

        # ✅ FIX: Dynamic IP - Mobile-லயும் QR scan work ஆகும்
        import socket
        try:
            host_ip = socket.gethostbyname(socket.gethostname())
        except:
            host_ip = "127.0.0.1"
        verify_url = f"http://{host_ip}:5000/verify/{cert_id}"

        # Generate QR code
        qr_path = os.path.join(QR_FOLDER, f"{cert_id}.png")
        if QR_AVAILABLE:
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(verify_url)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            qr_img.save(qr_path)

        # Save to database
        db = get_db()
        try:
            db.execute("""
                INSERT INTO certificates
                (certificate_id, student_id, student_name, student_email,
                 institution_id, institution_name, degree, major,
                 graduation_date, gpa, honors, blockchain_hash, block_index)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (cert_id, student_id, student_name, student_email,
                  inst_id, inst_name, degree, major,
                  graduation_date, gpa, honors, block_hash, block_index))
            db.commit()
            flash(f"✅ Certificate issued! ID: {cert_id} | Blockchain Hash: {block_hash[:20]}...", "success")
            return redirect(url_for("view_certificate", cert_id=cert_id))
        except Exception as e:
            flash(f"❌ Error: {str(e)}", "danger")
        finally:
            db.close()

    return render_template("issue_certificate.html")

# ─────────────────────────── VIEW CERTIFICATE ───────────────────────────

@app.route("/certificate/<cert_id>")
def view_certificate(cert_id):
    db = get_db()
    cert = db.execute(
        "SELECT * FROM certificates WHERE certificate_id=?", (cert_id,)
    ).fetchone()
    db.close()
    if not cert:
        flash("Certificate not found!", "danger")
        return redirect(url_for("index"))
    block_data = blockchain.find_certificate_by_id(cert_id)
    qr_file = f"qrcodes/{cert_id}.png"
    qr_available = QR_AVAILABLE and os.path.exists(os.path.join("static", "qrcodes", f"{cert_id}.png"))
    return render_template("certificate.html", cert=cert, block_data=block_data, qr_file=qr_file, qr_available=qr_available)

# ─────────────────────────── VERIFY CERTIFICATE ───────────────────────────

@app.route("/verify", methods=["GET", "POST"])
def verify():
    result = None
    if request.method == "POST":
        cert_id = request.form.get("certificate_id", "").strip()
        verifier_name = request.form.get("verifier_name", "Anonymous")
        verifier_email = request.form.get("verifier_email", "")

        db = get_db()
        cert = db.execute(
            "SELECT * FROM certificates WHERE certificate_id=?", (cert_id,)
        ).fetchone()

        if cert:
            block_data = blockchain.find_certificate_by_id(cert_id)
            chain_valid = blockchain.is_chain_valid()
            is_valid = (cert["status"] == "active") and (block_data is not None) and chain_valid

            result = {
                "found": True,
                "valid": is_valid,
                "cert": dict(cert),
                "block_data": block_data,
                "chain_valid": chain_valid,
                "status": cert["status"]
            }
            verification_result = "VALID" if is_valid else "INVALID"
        else:
            result = {"found": False, "valid": False}
            verification_result = "NOT_FOUND"

        # Log verification
        db.execute("""
            INSERT INTO verification_logs (certificate_id, verifier_name, verifier_email, verification_result)
            VALUES (?,?,?,?)
        """, (cert_id, verifier_name, verifier_email, verification_result))
        db.commit()
        db.close()

    return render_template("verify.html", result=result)

@app.route("/verify/<cert_id>")
def verify_by_id(cert_id):
    """Direct verification via QR code"""
    db = get_db()
    cert = db.execute(
        "SELECT * FROM certificates WHERE certificate_id=?", (cert_id,)
    ).fetchone()
    block_data = blockchain.find_certificate_by_id(cert_id)
    chain_valid = blockchain.is_chain_valid()

    if cert:
        is_valid = (cert["status"] == "active") and (block_data is not None) and chain_valid
        result = {
            "found": True,
            "valid": is_valid,
            "cert": dict(cert),
            "block_data": block_data,
            "chain_valid": chain_valid,
            "status": cert["status"]
        }
        db.execute("""
            INSERT INTO verification_logs (certificate_id, verifier_name, verification_result)
            VALUES (?,?,?)
        """, (cert_id, "QR Scan", "VALID" if is_valid else "INVALID"))
        db.commit()
    else:
        result = {"found": False, "valid": False}
    db.close()
    return render_template("verify.html", result=result, auto_verified=True)

# ─────────────────────────── REVOKE CERTIFICATE ───────────────────────────

@app.route("/institution/revoke/<cert_id>", methods=["POST"])
@institution_required
def revoke_certificate(cert_id):
    reason = request.form.get("reason", "No reason provided")
    db = get_db()
    cert = db.execute(
        "SELECT * FROM certificates WHERE certificate_id=? AND institution_id=?",
        (cert_id, session["institution_id"])
    ).fetchone()
    if cert:
        db.execute("""
            UPDATE certificates SET status='revoked', revoked_at=?, revocation_reason=?
            WHERE certificate_id=?
        """, (str(datetime.utcnow()), reason, cert_id))
        # Add revocation to blockchain
        blockchain.add_certificate({
            "type": "revocation",
            "certificate_id": cert_id,
            "reason": reason,
            "revoked_at": str(datetime.utcnow()),
            "revoked_by": session["institution_name"]
        })
        db.commit()
        flash(f"✅ Certificate {cert_id} has been revoked.", "warning")
    else:
        flash("❌ Certificate not found or unauthorized.", "danger")
    db.close()
    return redirect(url_for("institution_dashboard"))

# ─────────────────────────── STUDENT AUTH ───────────────────────────

@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        student_id = request.form["student_id"]
        password = hash_password(request.form["password"])
        dob = request.form.get("dob", "")
        db = get_db()
        try:
            db.execute(
                "INSERT INTO students (name, email, student_id, password, dob) VALUES (?,?,?,?,?)",
                (name, email, student_id, password, dob)
            )
            db.commit()
            flash("✅ Student registered successfully!", "success")
            return redirect(url_for("student_login"))
        except:
            flash("❌ Email or Student ID already exists!", "danger")
        finally:
            db.close()
    return render_template("student_register.html")

@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        email = request.form["email"]
        password = hash_password(request.form["password"])
        db = get_db()
        student = db.execute(
            "SELECT * FROM students WHERE email=? AND password=?", (email, password)
        ).fetchone()
        db.close()
        if student:
            session["user_id"] = student["id"]
            session["user_name"] = student["name"]
            session["student_id"] = student["student_id"]
            session["role"] = "student"
            return redirect(url_for("student_dashboard"))
        flash("❌ Invalid credentials!", "danger")
    return render_template("student_login.html")

@app.route("/student/dashboard")
@login_required
def student_dashboard():
    db = get_db()
    certs = db.execute(
        "SELECT * FROM certificates WHERE student_id=? ORDER BY issued_at DESC",
        (session["student_id"],)
    ).fetchall()
    db.close()
    return render_template("student_dashboard.html", certificates=certs)

# ─────────────────────────── ADMIN ───────────────────────────

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = hash_password(request.form["password"])
        db = get_db()
        admin = db.execute(
            "SELECT * FROM admins WHERE username=? AND password=?", (username, password)
        ).fetchone()
        db.close()
        if admin:
            session["is_admin"] = True
            session["admin_name"] = username
            return redirect(url_for("admin_dashboard"))
        flash("❌ Invalid admin credentials!", "danger")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    db = get_db()
    institutions = db.execute("SELECT * FROM institutions ORDER BY created_at DESC").fetchall()
    certificates = db.execute("SELECT * FROM certificates ORDER BY issued_at DESC").fetchall()
    verifications = db.execute("SELECT * FROM verification_logs ORDER BY verified_at DESC LIMIT 20").fetchall()
    students = db.execute("SELECT * FROM students ORDER BY created_at DESC").fetchall()
    stats = {
        "institutions": len(institutions),
        "certificates": len(certificates),
        "students": len(students),
        "verifications": db.execute("SELECT COUNT(*) as c FROM verification_logs").fetchone()["c"],
        "active_certs": db.execute("SELECT COUNT(*) as c FROM certificates WHERE status='active'").fetchone()["c"],
        "revoked_certs": db.execute("SELECT COUNT(*) as c FROM certificates WHERE status='revoked'").fetchone()["c"],
        "blockchain_blocks": len(blockchain.chain),
        "chain_valid": blockchain.is_chain_valid()
    }
    db.close()
    chain_info = blockchain.get_chain_info()
    return render_template("admin_dashboard.html",
                           institutions=institutions,
                           certificates=certificates,
                           verifications=verifications,
                           students=students,
                           stats=stats,
                           chain_info=chain_info)

# ─────────────────────────── BLOCKCHAIN API ───────────────────────────

@app.route("/api/blockchain")
def api_blockchain():
    return jsonify(blockchain.get_chain_info())

@app.route("/api/validate/<cert_id>")
def api_validate(cert_id):
    db = get_db()
    cert = db.execute(
        "SELECT * FROM certificates WHERE certificate_id=?", (cert_id,)
    ).fetchone()
    block = blockchain.find_certificate_by_id(cert_id)
    db.close()
    if cert and block:
        return jsonify({
            "valid": cert["status"] == "active",
            "certificate_id": cert_id,
            "student": cert["student_name"],
            "institution": cert["institution_name"],
            "degree": cert["degree"],
            "status": cert["status"],
            "blockchain_hash": cert["blockchain_hash"],
            "chain_valid": blockchain.is_chain_valid()
        })
    return jsonify({"valid": False, "message": "Certificate not found"}), 404

# ─────────────────────────── LOGOUT ───────────────────────────

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("index"))

# ─────────────────────────── LOGIN REDIRECT ───────────────────────────

@app.route("/login")
def login():
    return render_template("login.html")

# ─────────────────────────── MAIN ───────────────────────────

if __name__ == "__main__":
    init_db()
    print("🔗 Blockchain initialized with", len(blockchain.chain), "blocks")
    print("🚀 Starting Academic Certificate Verification System...")
    print("📌 Default Admin: username=admin, password=admin123")
    print("📌 Sample Institution: institution@abc.edu, password=inst123")
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
