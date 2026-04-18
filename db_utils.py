import sqlite3
import json
import numpy as np
from datetime import datetime
import os

class DBManager:
    def __init__(self, host='127.0.0.1', user='root', password='', database='attendance_db', use_sqlite=True):
        self.use_sqlite = use_sqlite
        self.db_path = 'attendance.db'
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database
        }
        self._initialize_db()

    def _get_connection(self):
        if self.use_sqlite:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        else:
            import mysql.connector
            try:
                # Try connecting to the database
                return mysql.connector.connect(**self.config)
            except mysql.connector.Error as err:
                # If database doesn't exist, try connecting without database to create it
                if err.errno == 1049: # Unknown database
                    temp_config = self.config.copy()
                    db_name = temp_config.pop('database')
                    conn = mysql.connector.connect(**temp_config)
                    cursor = conn.cursor()
                    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
                    cursor.close()
                    conn.close()
                    return mysql.connector.connect(**self.config)
                raise err

    def _initialize_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if self.use_sqlite:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    department TEXT,
                    email TEXT,
                    face_encoding TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_pk INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status TEXT,
                    FOREIGN KEY (employee_pk) REFERENCES employees(id)
                )
            """)
        else:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    employee_id VARCHAR(50) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    department VARCHAR(100),
                    email VARCHAR(100),
                    face_encoding LONGTEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    employee_pk INT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status VARCHAR(20),
                    FOREIGN KEY (employee_pk) REFERENCES employees(id)
                )
            """)
            
        conn.commit()
        cursor.close()
        conn.close()

    def add_employee(self, emp_id, name, department, email, encoding):
        conn = self._get_connection()
        cursor = conn.cursor()
        encoding_str = json.dumps(encoding.tolist())
        
        if self.use_sqlite:
            query = "INSERT INTO employees (employee_id, name, department, email, face_encoding) VALUES (?, ?, ?, ?, ?)"
            cursor.execute(query, (emp_id, name, department, email, encoding_str))
        else:
            query = "INSERT INTO employees (employee_id, name, department, email, face_encoding) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (emp_id, name, department, email, encoding_str))
            
        conn.commit()
        cursor.close()
        conn.close()
    def update_employee_encoding(self, emp_id, encoding):
        conn = self._get_connection()
        cursor = conn.cursor()
        encoding_str = json.dumps(encoding.tolist())
        
        if self.use_sqlite:
            query = "UPDATE employees SET face_encoding = ? WHERE employee_id = ?"
            cursor.execute(query, (encoding_str, emp_id))
        else:
            query = "UPDATE employees SET face_encoding = %s WHERE employee_id = %s"
            cursor.execute(query, (encoding_str, emp_id))
            
        conn.commit()
        cursor.close()
        conn.close()

    def get_all_employees(self):
        conn = self._get_connection()
        # Row factory for sqlite or dictionary=True for mysql
        if self.use_sqlite:
            cursor = conn.cursor()
        else:
            cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM employees")
        rows = cursor.fetchall()
        
        emps = []
        for row in rows:
            emp = dict(row)
            emp['face_encoding'] = np.array(json.loads(emp['face_encoding']))
            emps.append(emp)
            
        cursor.close()
        conn.close()
        return emps

    def log_attendance(self, employee_pk, status='Entry'):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if self.use_sqlite:
            query = "INSERT INTO attendance (employee_pk, status, timestamp) VALUES (?, ?, ?)"
            cursor.execute(query, (employee_pk, status, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        else:
            query = "INSERT INTO attendance (employee_pk, status) VALUES (%s, %s)"
            cursor.execute(query, (employee_pk, status))
            
        conn.commit()
        cursor.close()
        conn.close()

    def get_todays_attendance(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if self.use_sqlite:
            query = """
                SELECT e.name, e.employee_id, a.timestamp, a.status 
                FROM attendance a 
                JOIN employees e ON a.employee_pk = e.id 
                WHERE DATE(a.timestamp) = DATE('now')
                ORDER BY a.timestamp DESC
            """
        else:
            query = """
                SELECT e.name, e.employee_id, a.timestamp, a.status 
                FROM attendance a 
                JOIN employees e ON a.employee_pk = e.id 
                WHERE DATE(a.timestamp) = CURDATE()
                ORDER BY a.timestamp DESC
            """
            
        if self.use_sqlite:
            cursor = conn.cursor()
        else:
            cursor = conn.cursor(dictionary=True)
            
        cursor.execute(query)
        rows = cursor.fetchall()
        res = [dict(row) for row in rows]
        
        cursor.close()
        conn.close()
        return res

    def get_monthly_stats(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if self.use_sqlite:
            query = """
                SELECT DATE(timestamp) as date, COUNT(*) as count 
                FROM attendance 
                WHERE timestamp >= DATE('now', '-30 days')
                GROUP BY DATE(timestamp)
            """
        else:
            query = """
                SELECT DATE(timestamp) as date, COUNT(*) as count 
                FROM attendance 
                WHERE timestamp >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
                GROUP BY DATE(timestamp)
            """
            
        if self.use_sqlite:
            cursor = conn.cursor()
        else:
            cursor = conn.cursor(dictionary=True)
            
        cursor.execute(query)
        rows = cursor.fetchall()
        res = [dict(row) for row in rows]
        
        cursor.close()
        conn.close()
        return res

    def get_person_wise_stats(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT e.name, COUNT(a.id) as attendance_count 
            FROM employees e
            LEFT JOIN attendance a ON e.id = a.employee_pk
            GROUP BY e.name
            ORDER BY attendance_count DESC
        """
            
        if self.use_sqlite:
            cursor = conn.cursor()
        else:
            cursor = conn.cursor(dictionary=True)
            
        cursor.execute(query)
        rows = cursor.fetchall()
        res = [dict(row) for row in rows]
        
        cursor.close()
        conn.close()
        return res
