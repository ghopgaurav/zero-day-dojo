"""Initialize TechCorp Employee Portal Database"""
import sqlite3
import os

def init_db():
    # Remove old database
    if os.path.exists('app.db'):
        os.remove('app.db')
    
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    # Create employees table
    cursor.execute('''
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL,
            hire_date TEXT NOT NULL
        )
    ''')
    
    # Insert realistic employee data
    employees = [
        ('EMP001', 'admin123', 'Sarah Johnson', 'sarah.johnson@techcorp.com', 'Engineering', 'admin', '2020-01-15'),
        ('EMP002', 'pass456', 'Michael Chen', 'michael.chen@techcorp.com', 'Engineering', 'developer', '2021-03-22'),
        ('EMP003', 'secure789', 'Emily Rodriguez', 'emily.rodriguez@techcorp.com', 'HR', 'manager', '2019-07-10'),
        ('EMP004', 'welcome2024', 'David Kim', 'david.kim@techcorp.com', 'Sales', 'sales_rep', '2022-05-18'),
        ('EMP005', 'password', 'Jessica Williams', 'jessica.williams@techcorp.com', 'Marketing', 'manager', '2020-11-03'),
        ('EMP006', 'tech2024', 'Robert Taylor', 'robert.taylor@techcorp.com', 'Engineering', 'developer', '2023-02-14'),
        ('EMP007', 'hr2024', 'Amanda Brown', 'amanda.brown@techcorp.com', 'HR', 'hr_specialist', '2021-09-01'),
        ('EMP008', 'sales123', 'James Wilson', 'james.wilson@techcorp.com', 'Sales', 'sales_rep', '2022-08-20'),
    ]
    
    cursor.executemany('''
        INSERT INTO employees (employee_id, password, name, email, department, role, hire_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', employees)
    
    conn.commit()
    conn.close()
    
    print("✅ TechCorp Employee Portal database initialized successfully!")
    print("\n📋 Test Accounts:")
    print("   Admin: EMP001 / admin123")
    print("   Developer: EMP002 / pass456")
    print("   HR Manager: EMP003 / secure789")
    print("   Sales Rep: EMP004 / welcome2024")

if __name__ == '__main__':
    init_db()
