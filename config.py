# Configuration settings for Smart Attendance System

# Database Settings
USE_SQLITE = True  # Set to False to use MySQL Workbench/Enterprise
SQLITE_DB_PATH = 'attendance.db'

MYSQL_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',  # UPDATE THIS WITH YOUR MYSQL PASSWORD
    'database': 'attendance_db'
}

# AI Model Settings
FACE_RECOGNITION_THRESHOLD = 0.8  # Lower means stricter matching
FACE_DETECTION_CONFIDENCE = 0.9
FACE_LOG_INTERVAL = 600  # 10 minutes (600 seconds) between logs for same person

# SMTP Email Alert Settings
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "thirthaprasadcn@gmail.com"
SENDER_PASSWORD = "" # Required for email alerts
ADMIN_EMAIL = "thirthaprasadcn@gmail.com"

# UI Settings
PAGE_TITLE = "VisionTrack AI Pro - Enterprise Biometrics"
PAGE_ICON = "🛡️"
VERSION = "v3.0 Ultra Professional"
