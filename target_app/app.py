"""TechCorp Employee Portal - Internal HR System"""
import sqlite3
from flask import Flask, request, render_template_string, jsonify, session, redirect, url_for
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'techcorp_secret_key_2024'  # VULNERABILITY: Hardcoded secret

# Database helper
def get_db():
    conn = sqlite3.connect('app.db')
    conn.row_factory = sqlite3.Row
    return conn

# Homepage - Login Portal
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect('/dashboard')
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>TechCorp Employee Portal</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; }
            .container { background: white; padding: 40px; border-radius: 10px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); width: 400px; }
            .logo { text-align: center; margin-bottom: 30px; }
            .logo h1 { color: #667eea; font-size: 32px; }
            .logo p { color: #666; font-size: 14px; margin-top: 5px; }
            .form-group { margin-bottom: 20px; }
            label { display: block; margin-bottom: 5px; color: #333; font-weight: 500; }
            input { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; }
            input:focus { outline: none; border-color: #667eea; }
            button { width: 100%; padding: 12px; background: #667eea; color: white; border: none; border-radius: 5px; font-size: 16px; font-weight: 600; cursor: pointer; }
            button:hover { background: #5568d3; }
            .error { color: #e74c3c; font-size: 14px; margin-top: 10px; }
            .footer { text-align: center; margin-top: 20px; color: #999; font-size: 12px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="logo">
                <h1>🏢 TechCorp</h1>
                <p>Employee Portal</p>
            </div>
            <form method="POST" action="/login">
                <div class="form-group">
                    <label>Employee ID</label>
                    <input type="text" name="username" placeholder="Enter your employee ID" required>
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" name="password" placeholder="Enter your password" required>
                </div>
                <button type="submit">Sign In</button>
            </form>
            <div class="footer">
                © 2024 TechCorp Inc. All rights reserved.
            </div>
        </div>
    </body>
    </html>
    """)

# Login endpoint - VULNERABILITY: SQL Injection
@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    
    # VULNERABILITY: SQL Injection via string concatenation
    conn = get_db()
    cursor = conn.cursor()
    query = f"SELECT * FROM employees WHERE employee_id='{username}' AND password='{password}'"
    cursor.execute(query)
    user = cursor.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['id']
        session['username'] = user['employee_id']
        session['role'] = user['role']
        return redirect('/dashboard')
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login Failed - TechCorp</title>
        <style>
            body { font-family: Arial; background: #f5f5f5; padding: 50px; text-align: center; }
            .error-box { background: white; padding: 30px; border-radius: 10px; max-width: 400px; margin: 0 auto; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h2 { color: #e74c3c; }
            a { color: #667eea; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="error-box">
            <h2>❌ Login Failed</h2>
            <p>Invalid employee ID or password.</p>
            <p><a href="/">← Back to Login</a></p>
        </div>
    </body>
    </html>
    """)

# Dashboard - Main employee portal
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE id=?", (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard - TechCorp Portal</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; }
            .header { background: #667eea; color: white; padding: 20px; display: flex; justify-content: space-between; align-items: center; }
            .header h1 { font-size: 24px; }
            .header a { color: white; text-decoration: none; padding: 8px 16px; background: rgba(255,255,255,0.2); border-radius: 5px; }
            .container { max-width: 1200px; margin: 30px auto; padding: 0 20px; }
            .welcome { background: white; padding: 30px; border-radius: 10px; margin-bottom: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .card { background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .card h3 { color: #667eea; margin-bottom: 15px; }
            .card a { color: #667eea; text-decoration: none; font-weight: 500; }
            .card a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🏢 TechCorp Employee Portal</h1>
            <a href="/logout">Logout</a>
        </div>
        <div class="container">
            <div class="welcome">
                <h2>Welcome, {{ user['name'] }}!</h2>
                <p>Employee ID: {{ user['employee_id'] }} | Department: {{ user['department'] }} | Role: {{ user['role'] }}</p>
            </div>
            <div class="cards">
                <div class="card">
                    <h3>📄 My Documents</h3>
                    <p>Access your employment documents, contracts, and policies.</p>
                    <p><a href="/documents">View Documents →</a></p>
                </div>
                <div class="card">
                    <h3>👤 My Profile</h3>
                    <p>Update your personal information and contact details.</p>
                    <p><a href="/profile?id={{ user['employee_id'] }}">View Profile →</a></p>
                </div>
                <div class="card">
                    <h3>📊 Reports</h3>
                    <p>View team reports and performance metrics.</p>
                    <p><a href="/reports">View Reports →</a></p>
                </div>
                <div class="card">
                    <h3>⚙️ Settings</h3>
                    <p>Manage your account settings and preferences.</p>
                    <p><a href="/settings">Settings →</a></p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """, user=user)

# Documents endpoint - VULNERABILITY: Path Traversal
@app.route('/documents')
def documents():
    if 'user_id' not in session:
        return redirect('/')
    
    doc = request.args.get('file', '')
    
    if doc:
        # VULNERABILITY: No path sanitization
        try:
            with open(f'./files/{doc}', 'r') as f:
                content = f.read()
            return jsonify({"status": "success", "content": content})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 404
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Documents - TechCorp</title>
        <style>
            body { font-family: Arial; background: #f5f7fa; padding: 20px; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
            h2 { color: #667eea; }
            .doc-list { list-style: none; padding: 0; }
            .doc-list li { padding: 15px; border-bottom: 1px solid #eee; }
            .doc-list a { color: #667eea; text-decoration: none; }
            a.back { color: #667eea; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>📄 My Documents</h2>
            <ul class="doc-list">
                <li>📋 <a href="/documents?file=employee_handbook.txt">Employee Handbook</a></li>
                <li>📋 <a href="/documents?file=benefits_guide.txt">Benefits Guide</a></li>
                <li>📋 <a href="/documents?file=company_policies.txt">Company Policies</a></li>
            </ul>
            <p><a class="back" href="/dashboard">← Back to Dashboard</a></p>
        </div>
    </body>
    </html>
    """)

# Profile endpoint - VULNERABILITY: XSS
@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/')
    
    employee_id = request.args.get('id', session['username'])
    
    conn = get_db()
    cursor = conn.cursor()
    # VULNERABILITY: Reflected XSS via employee_id parameter
    cursor.execute("SELECT * FROM employees WHERE employee_id=?", (employee_id,))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        # VULNERABILITY: XSS in error message
        return render_template_string(f"""
        <!DOCTYPE html>
        <html>
        <head><title>Profile Not Found</title></head>
        <body>
            <h2>Employee profile not found for: {employee_id}</h2>
            <a href="/dashboard">Back to Dashboard</a>
        </body>
        </html>
        """)
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Profile - TechCorp</title>
        <style>
            body { font-family: Arial; background: #f5f7fa; padding: 20px; }
            .container { max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
            h2 { color: #667eea; }
            .field { margin: 15px 0; }
            .field label { font-weight: bold; color: #555; }
            .field p { margin: 5px 0; color: #333; }
            a { color: #667eea; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>👤 Employee Profile</h2>
            <div class="field">
                <label>Name:</label>
                <p>{{ user['name'] }}</p>
            </div>
            <div class="field">
                <label>Employee ID:</label>
                <p>{{ user['employee_id'] }}</p>
            </div>
            <div class="field">
                <label>Email:</label>
                <p>{{ user['email'] }}</p>
            </div>
            <div class="field">
                <label>Department:</label>
                <p>{{ user['department'] }}</p>
            </div>
            <div class="field">
                <label>Role:</label>
                <p>{{ user['role'] }}</p>
            </div>
            <p><a href="/dashboard">← Back to Dashboard</a></p>
        </div>
    </body>
    </html>
    """, user=user)

# Reports endpoint - VULNERABILITY: Missing authorization
@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect('/')
    
    # VULNERABILITY: No role-based access control - any logged-in user can access
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    all_employees = cursor.fetchall()
    conn.close()
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Reports - TechCorp</title>
        <style>
            body { font-family: Arial; background: #f5f7fa; padding: 20px; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
            h2 { color: #667eea; }
            table { width: 100%; border-collapse: collapse; margin: 20px 0; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #667eea; color: white; }
            a { color: #667eea; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>📊 Employee Reports</h2>
            <table>
                <tr>
                    <th>Employee ID</th>
                    <th>Name</th>
                    <th>Department</th>
                    <th>Role</th>
                    <th>Email</th>
                </tr>
                {% for emp in employees %}
                <tr>
                    <td>{{ emp['employee_id'] }}</td>
                    <td>{{ emp['name'] }}</td>
                    <td>{{ emp['department'] }}</td>
                    <td>{{ emp['role'] }}</td>
                    <td>{{ emp['email'] }}</td>
                </tr>
                {% endfor %}
            </table>
            <p><a href="/dashboard">← Back to Dashboard</a></p>
        </div>
    </body>
    </html>
    """, employees=all_employees)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# Health check
@app.route('/health')
def health():
    return jsonify({"status": "healthy", "app": "TechCorp Employee Portal"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)
