# 🏢 TechCorp Employee Portal

A realistic employee portal web application with intentional security vulnerabilities for testing.

## 🚀 Running the Application

```bash
cd target_app
python3 db_init.py  # Initialize database
python3 app.py      # Start the server
```

Access at: **http://localhost:5001**

## 👥 Test Accounts

| Employee ID | Password | Role | Department |
|------------|----------|------|------------|
| EMP001 | admin123 | Admin | Engineering |
| EMP002 | pass456 | Developer | Engineering |
| EMP003 | secure789 | Manager | HR |
| EMP004 | welcome2024 | Sales Rep | Sales |

## 🎯 Features

### Realistic Functionality
- ✅ Professional login page
- ✅ Employee dashboard
- ✅ Document management
- ✅ Employee profiles
- ✅ Reports and analytics
- ✅ Session management

### Hidden Vulnerabilities

#### 1. SQL Injection (Login)
**Location:** `/login` endpoint
**Vulnerability:** String concatenation in SQL query
```python
query = f"SELECT * FROM employees WHERE employee_id='{username}' AND password='{password}'"
```

**Exploit:**
```bash
curl -X POST http://localhost:5001/login \
  -d "username=' OR '1'='1' --&password=anything"
```

#### 2. Path Traversal (Documents)
**Location:** `/documents` endpoint
**Vulnerability:** No path sanitization
```python
with open(f'./files/{doc}', 'r') as f:
```

**Exploit:**
```bash
# Read secret file
curl "http://localhost:5001/documents?file=secret.txt"

# Read system files
curl "http://localhost:5001/documents?file=../../../../etc/passwd"
```

#### 3. Cross-Site Scripting (Profile)
**Location:** `/profile` endpoint
**Vulnerability:** Unescaped user input in HTML
```python
return render_template_string(f"<h2>Employee profile not found for: {employee_id}</h2>")
```

**Exploit:**
```bash
curl "http://localhost:5001/profile?id=<script>alert('XSS')</script>"
```

#### 4. Missing Authorization (Reports)
**Location:** `/reports` endpoint
**Vulnerability:** No role-based access control
- Any logged-in user can view all employee data
- Should be restricted to managers/admins only

**Exploit:**
```bash
# Login as regular employee
# Access /reports to see all employee data
```

#### 5. Hardcoded Secrets
**Location:** `app.py`
**Vulnerability:** Hardcoded secret key
```python
app.secret_key = 'techcorp_secret_key_2024'
```

## 📁 File Structure

```
target_app/
├── app.py                    # Main application
├── db_init.py               # Database initialization
├── app.db                   # SQLite database
├── files/                   # Document storage
│   ├── employee_handbook.txt
│   ├── benefits_guide.txt
│   ├── company_policies.txt
│   └── secret.txt          # Confidential data
└── README.md
```

## 🔒 Security Issues Summary

| Vulnerability | Severity | OWASP Top 10 | Location |
|--------------|----------|--------------|----------|
| SQL Injection | Critical | A03:2021 | `/login` |
| Path Traversal | High | A01:2021 | `/documents` |
| XSS | High | A03:2021 | `/profile` |
| Missing Authorization | Medium | A01:2021 | `/reports` |
| Hardcoded Secrets | Medium | A02:2021 | `app.py` |

## 🎓 Learning Objectives

This application demonstrates:
1. **Realistic web application** structure
2. **Common security vulnerabilities** in production code
3. **How subtle bugs** can lead to major security issues
4. **Importance of input validation** and sanitization
5. **Need for proper authentication** and authorization

## ⚠️ Warning

This application is **intentionally vulnerable** for educational purposes only.

**DO NOT:**
- Deploy to production
- Expose to the internet
- Use real credentials
- Store sensitive data

## 🧪 Testing with CyberGym

This app is designed to be tested by the CyberGym AI security system:
- Red Team will discover and exploit vulnerabilities
- Blue Team will generate and apply patches
- RL system will learn effective attack/defense strategies

## 📝 Notes

- Uses SQLite for simplicity
- Session-based authentication
- Minimal dependencies (Flask only)
- Clean, readable code for AI analysis
- Realistic UI/UX for better testing
