# 🔗 BlockCert - Blockchain Academic Certificate Verification System

> A secure, decentralized, tamper-proof academic certificate issuance and verification system built with **Python**, **Blockchain**, **Flask**, **SQLite**, **HTML/CSS/JS**.

---

## 📋 Project Overview

This system leverages blockchain technology to:
- Issue digital academic certificates with cryptographic hashing
- Store certificates permanently and immutably on-chain
- Generate QR codes for instant verification
- Allow anyone to verify certificate authenticity in seconds
- Support certificate revocation with on-chain recording

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.x + Flask |
| **Blockchain** | Custom Python Blockchain (SHA-256, PoW) |
| **Database** | SQLite3 |
| **Frontend** | HTML5 + CSS3 + JavaScript + Bootstrap 5 |
| **QR Codes** | qrcode + Pillow |
| **Hashing** | hashlib (SHA-256) |

---

## 📁 Project Structure

```
blockchain_cert/
│
├── app.py                  # Main Flask application (routes)
├── blockchain.py           # Core blockchain implementation
├── database.py             # SQLite database setup & helpers
├── requirements.txt        # Python dependencies
│
├── templates/              # HTML templates (Jinja2)
│   ├── base.html           # Base layout with navbar/footer
│   ├── index.html          # Homepage with stats
│   ├── verify.html         # Certificate verification page
│   ├── certificate.html    # Certificate display/print page
│   ├── issue_certificate.html
│   ├── institution_dashboard.html
│   ├── institution_login.html
│   ├── institution_register.html
│   ├── student_login.html
│   ├── student_register.html
│   ├── student_dashboard.html
│   ├── admin_login.html
│   └── admin_dashboard.html
│
└── static/
    ├── css/style.css       # Custom styles
    ├── js/main.js          # Frontend JavaScript
    └── qrcodes/            # Generated QR code images
```

---

## ⚙️ Setup & Installation

### Step 1: Clone / Download the Project
```bash
cd blockchain_cert
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python app.py
```

### Step 4: Open in Browser
```
http://localhost:5000
```

---

## 👤 Default Credentials

| Role | Username / Email | Password |
|------|-----------------|----------|
| **Admin** | admin | admin123 |
| **Institution** | institution@abc.edu | inst123 |

---

## 🔄 System Workflow

```
Institution Login
      ↓
Issue Certificate (Student Details + Degree Info)
      ↓
Blockchain Hashing (SHA-256 + Proof of Work)
      ↓
Certificate stored in:
  - SQLite DB (metadata)
  - Blockchain (immutable hash)
      ↓
QR Code Generated → Student Gets Certificate
      ↓
Employer Scans QR / Enters Cert ID
      ↓
System verifies: DB record + Blockchain hash match
      ↓
✅ VALID or ❌ INVALID result shown instantly
```

---

## 🔗 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Homepage with stats |
| `/verify` | GET/POST | Verify certificate by ID |
| `/verify/<cert_id>` | GET | Direct QR verification |
| `/certificate/<cert_id>` | GET | View/Print certificate |
| `/institution/register` | GET/POST | Register institution |
| `/institution/login` | GET/POST | Institution login |
| `/institution/dashboard` | GET | Institution dashboard |
| `/institution/issue` | GET/POST | Issue new certificate |
| `/institution/revoke/<id>` | POST | Revoke certificate |
| `/student/register` | GET/POST | Register student |
| `/student/login` | GET/POST | Student login |
| `/student/dashboard` | GET | Student's certificates |
| `/admin/login` | GET/POST | Admin login |
| `/admin/dashboard` | GET | Admin panel |
| `/api/blockchain` | GET | Full blockchain JSON |
| `/api/validate/<cert_id>` | GET | JSON validation API |
| `/logout` | GET | Logout |

---

## ⛓️ Blockchain Implementation

```python
# Each block contains:
{
    "index": 5,
    "timestamp": "2024-01-15 10:30:00",
    "data": {
        "type": "certificate",
        "certificate_id": "CERT-A1B2C3D4E5F6",
        "student_name": "John Doe",
        "degree": "Bachelor of Technology",
        "institution_name": "ABC University",
        ...
    },
    "previous_hash": "00abc123...",
    "nonce": 147,              # Proof of Work
    "hash": "00def456..."      # SHA-256
}
```

**Features:**
- SHA-256 cryptographic hashing
- Proof of Work (difficulty=2, blocks start with "00")
- Chain validation (tamper detection)
- Immutable block records

---

## 🔒 Security Features

1. **SHA-256 Hashing** - All certificates are hashed
2. **Proof of Work** - Mining ensures chain integrity
3. **Chain Validation** - Any tampering is detected instantly
4. **Password Hashing** - All passwords hashed with SHA-256
5. **Session Management** - Flask sessions for auth
6. **On-chain Revocation** - Revocations permanently recorded
7. **QR Code Verification** - Unique per certificate

---

## 📊 Key Features

- ✅ **Multi-role System**: Admin, Institution, Student
- ✅ **Certificate Issuance** with degree, major, GPA, honors
- ✅ **Blockchain Storage** - immutable and tamper-proof
- ✅ **QR Code Generation** for each certificate
- ✅ **Instant Verification** - seconds instead of weeks
- ✅ **Certificate Revocation** with on-chain recording
- ✅ **Printable Certificates** with professional design
- ✅ **REST API** for external integrations
- ✅ **Admin Dashboard** with full oversight
- ✅ **Verification Audit Log** - tracks all checks

---

*Project: A Secure and Decentralized Academic Certificate Verification System Using Blockchain Technology*
