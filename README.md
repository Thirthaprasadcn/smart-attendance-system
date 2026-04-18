# Smart Attendance System (Face Recognition + Tracking)

This is a premium smart attendance system built with YOLOv8, FaceNet, and Streamlit.

## Features
- **Face Detection**: YOLOv8-face for high accuracy.
- **Tracking**: Built-in YOLOv8 tracking (ByteTrack) to prevent multiple logs for the same person in the same session.
- **Recognition**: FaceNet (InceptionResnetV1) for robust face embeddings.
- **Database**: MySQL integration via MySQL Workbench.
- **Dashboard**: Streamlit-based interface for real-time monitoring and analytics.
- **Alerts**: Email notifications for recognition events.

## Setup Instructions

### 1. Database Setup
1. Open **MySQL Workbench**.
2. Run the `database_setup.py` script to create the `attendance_db` and tables:
   ```bash
   python database_setup.py
   ```
   *Note: If your MySQL password is not blank, edit the `config` dictionary in `database_setup.py` first.*

### 2. Environment Setup
Install the required libraries:
```bash
pip install opencv-python ultralytics facenet-pytorch mysql-connector-python pandas streamlit-option-menu sqlalchemy plotly torch torchvision
```

### 3. Running the Application
Start the Streamlit dashboard:
```bash
streamlit run app.py
```

## How to Use
1. **Register**: Go to the "Register" tab to add employees. Capture a clear face photo.
2. **Monitor**: Go to the "Dashboard" tab. The system will recognize faces in real-time and log attendance in the MySQL database.
3. **Analytics**: Review daily and monthly attendance trends in the "Analytics" tab.
4. **Settings**: Configure your DB connection and Email alerts in the "Settings" tab.

## MySQL Workbench Integration
To view your data in **MySQL Workbench**:
1. Connect to your MySQL instance.
2. Open the `attendance_db` database.
3. You will find two main tables:
   - `employees`: Stores names, emails, and biometric encodings.
   - `attendance`: Stores real-time presence logs with timestamps.
4. Run this query to see daily presence:
   ```sql
   SELECT e.name, a.timestamp, a.status 
   FROM attendance a 
   JOIN employees e ON a.employee_pk = e.id 
   ORDER BY a.timestamp DESC;
   ```
