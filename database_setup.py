import mysql.connector
from mysql.connector import errorcode

def setup_database(config):
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        # Create Database
        cursor.execute("CREATE DATABASE IF NOT EXISTS attendance_db")
        cursor.execute("USE attendance_db")
        
        # Create Employees Table
        # Face encoding will be stored as a long blob or JSON string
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
        
        # Create Attendance Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_pk INT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(20),
                FOREIGN KEY (employee_pk) REFERENCES employees(id)
            )
        """)
        
        print("Database and tables setup successfully!")
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("Database does not exist")
        else:
            print(err)

if __name__ == "__main__":
    # Default connection config for setup (without DB first)
    config = {
        'user': 'root',
        'password': '',
        'host': '127.0.0.1',
    }
    setup_database(config)
