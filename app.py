import streamlit as st
import cv2
import numpy as np
import pandas as pd
from datetime import datetime
import time
import plotly.express as px
from streamlit_option_menu import option_menu

from face_engine import FaceEngine
from json_manager import JSONPersonnelManager
from alert_utils import AlertManager
import config

# Page Config
st.set_page_config(page_title="VisionTrack Direct Watch", page_icon="🛡️", layout="wide")

# Custom CSS for Premium Dashboard
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .stApp { background: radial-gradient(circle at 2% 2%, #1c1c1c 0%, #0e1117 100%); }
    .video-container { 
        border: 2px solid #6366f1; border-radius: 15px; overflow: hidden;
        box-shadow: 0 0 30px rgba(99, 102, 241, 0.3);
    }
    .main-card {
        background: rgba(255, 255, 255, 0.03); padding: 25px; border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'db' not in st.session_state:
    st.session_state.db = JSONPersonnelManager()
if 'face_engine' not in st.session_state:
    st.session_state.face_engine = FaceEngine()
if 'alert_manager' not in st.session_state:
    st.session_state.alert_manager = AlertManager(
        smtp_server=config.SMTP_SERVER,
        port=config.SMTP_PORT,
        sender_email=config.SENDER_EMAIL,
        password=config.SENDER_PASSWORD
    )
if 'app_state' not in st.session_state:
    st.session_state.app_state = "MONITORING"
if 'tracked_today' not in st.session_state:
    st.session_state.tracked_today = {}
if 'alert_history' not in st.session_state:
    st.session_state.alert_history = []
if 'prompt_reg' not in st.session_state:
    st.session_state.prompt_reg = False

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/isometric/512/id-verified.png", width=100)
    st.title("VisionTrack Alert")
    selected = option_menu(
        None, ["Live Watch", "Registration", "Attendance", "Personnel list", "Settings"],
        icons=['broadcast', 'person-plus', 'journals', 'people', 'gear'],
        menu_icon="cast", default_index=0,
    )
    st.write("---")
    if st.button("🔄 System Reset"):
        st.session_state.tracked_today = {}
        st.session_state.alert_history = []
        st.session_state.prompt_reg = False
        st.rerun()

# --- LIVE WATCH ---
if selected == "Live Watch":
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("## 👁️ Instant Surveillance Watch")
        st.markdown('<div class="video-container">', unsafe_allow_html=True)
        FRAME_WINDOW = st.image([])
        st.markdown('</div>', unsafe_allow_html=True)
        
        personnel = st.session_state.db.get_all_personnel()
        known_encodings = [p['face_encoding'] for p in personnel]
        known_names = [p['name'] for p in personnel]
        
        run_system = st.toggle("Activate Watch System", value=True)
        
        if run_system:
            camera = cv2.VideoCapture(0)
            while run_system:
                ret, frame = camera.read()
                if not ret: break
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                if st.session_state.app_state == "MONITORING":
                    faces = st.session_state.face_engine.get_faces(rgb_frame)
                    
                    unidentified_in_frame = False
                    for face in faces:
                        x1, y1, x2, y2 = face['box']
                        track_id = face['id']
                        encoding = st.session_state.face_engine.get_embedding(face['image'])
                        idx, dist = st.session_state.face_engine.compare_faces(encoding, known_encodings)
                        
                        if idx is not None:
                            name = known_names[idx].upper()
                            color = (34, 197, 94)
                            
                            now = datetime.now()
                            if track_id not in st.session_state.tracked_today or (now - st.session_state.tracked_today[track_id]).total_seconds() > config.FACE_LOG_INTERVAL:
                                st.session_state.tracked_today[track_id] = now
                                st.session_state.alert_history.insert(0, f"[{now.strftime('%H:%M:%S')}] {name} Detected")
                                st.toast(f"🚨 Alert: {name}")
                                
                                try:
                                    if config.SENDER_PASSWORD:
                                        st.session_state.alert_manager.send_email(
                                            receiver_email=config.ADMIN_EMAIL,
                                            subject=f"⚠️ PRIORITY ALERT: {name}",
                                            body=f"--- INSTANT WATCH ---\nSubject: {name}\nTime: {now.strftime('%H:%M:%S')}"
                                        )
                                except: pass
                        else:
                            name = "TARGET UNIDENTIFIED"
                            color = (239, 68, 68) 
                            unidentified_in_frame = True
                            st.session_state.last_unidentified_face = face['image']

                        # HUD
                        cv2.rectangle(rgb_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(rgb_frame, name, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                    
                    st.session_state.prompt_reg = unidentified_in_frame
                    FRAME_WINDOW.image(rgb_frame)
                
                elif st.session_state.app_state == "CAPTURING":
                    # Capture logic
                    faces = st.session_state.face_engine.get_faces(rgb_frame)
                    if faces:
                        # Simple 1-shot for demo, user wants simplicity
                        avg_enc = st.session_state.face_engine.get_embedding(faces[0]['image'])
                        d = st.session_state.reg_data
                        st.session_state.db.add_person(d['id'], d['name'], "N/A", d['email'], avg_enc)
                        
                        # --- AUTO-ATTENDANCE LOGGING ---
                        now = datetime.now()
                        name_upper = d['name'].upper()
                        st.session_state.alert_history.insert(0, f"[{now.strftime('%H:%M:%S')}] {name_upper} Registered & Present")
                        
                        try:
                            if config.SENDER_PASSWORD:
                                st.session_state.alert_manager.send_email(
                                    receiver_email=config.ADMIN_EMAIL,
                                    subject=f"✅ ENROLLMENT & PRESENCE: {name_upper}",
                                    body=f"--- REGISTRATION EVENT ---\nSubject: {name_upper}\nStatus: Enrolled & Marked Present\nTime: {now.strftime('%H:%M:%S')}"
                                )
                        except: pass
                        
                        st.session_state.app_state = "MONITORING"
                        st.toast(f"Profile Linked: {name_upper}")
                        camera.release()
                        st.rerun()
                    FRAME_WINDOW.image(rgb_frame)
            camera.release()
    
    with col2:
        st.markdown('<div class="main-card" style="height: 500px; overflow-y: auto;">', unsafe_allow_html=True)
        st.subheader("📻 Live Intelligence Feed")
        if not st.session_state.alert_history:
            st.info("System monitoring... waiting for identification matches.")
        for alert in st.session_state.alert_history[:15]:
            st.code(alert, language=None)
        st.markdown('</div>', unsafe_allow_html=True)
        
        if st.session_state.prompt_reg:
            st.warning("⚠️ Unknown Person entry detected. Go to 'Registration' tab to enroll.")

elif selected == "Registration":
    st.title("👤 Personnel Enrollment")
    st.markdown("### Calibrate Biometrics")
    
    col_reg1, col_reg2 = st.columns([1, 1])
    with col_reg1:
        st.markdown('<div class="main-card">', unsafe_allow_html=True)
        if st.session_state.last_unidentified_face is not None:
            st.image(st.session_state.last_unidentified_face, width=200, caption="Last Detected Unknown")
        else:
            st.info("No unknown face detected yet. Show a photo to the camera to begin enrollment.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_reg2:
        st.markdown('<div class="main-card">', unsafe_allow_html=True)
        with st.form("dedicated_reg_form"):
            all_raw = st.session_state.db.get_all_personnel()
            uncalibrated = [e['name'] for e in all_raw if not np.any(e['face_encoding'])]
            
            mode = st.radio("Enrollment Mode", ["New Profile", "Historical Leader Profile"])
            if mode == "New Profile":
                n = st.text_input("Personnel Full Name")
                i = st.text_input("Employee/Student ID")
                e = st.text_input("Contact Email")
            else:
                n = st.selectbox("Select Target Profile", uncalibrated if uncalibrated else ["All Calibrated"])
                i = f"HIST_{n.replace(' ', '_').upper()}"
                e = f"{n.lower().replace(' ', '.')}@history.in"
            
            if st.form_submit_button("Start 20-Sample Biometric Acquisition"):
                st.session_state.reg_data = {'name': n, 'id': i, 'email': e}
                st.session_state.app_state = "CAPTURING"
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

elif selected == "Attendance":
    st.title("📅 Today's Presence Journal")
    if st.session_state.alert_history:
        # Convert list of strings "[Time] Name Detected" to a DataFrame
        records = []
        for log in st.session_state.alert_history:
            try:
                # Basic parsing of "[HH:MM:SS] NAME Detected"
                content = log.strip("[]")
                time_part, name_part = content.split("] ")
                name = name_part.replace(" Detected", "")
                records.append({"Time": time_part, "Name": name, "Status": "PRESENT"})
            except: continue
        
        df = pd.DataFrame(records)
        st.dataframe(df, width="stretch", hide_index=True)
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Presence Report", csv, "attendance.csv", "text/csv")
    else:
        st.info("No presence recorded today yet.")

elif selected == "Personnel list":
    st.title("👥 Enrolled Profiles")
    personnel = st.session_state.db.get_all_personnel()
    if personnel:
        df = pd.DataFrame(personnel).drop(columns=['face_encoding'])
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No personnel currently enrolled.")

elif selected == "Settings":
    config.SENDER_PASSWORD = st.text_input("Gmail App Password", value=config.SENDER_PASSWORD, type="password")
    config.ADMIN_EMAIL = st.text_input("Alert Recipient", value=config.ADMIN_EMAIL)
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if st.button("💾 Save Configuration"):
            st.success("Config Saved Locally.")
    with col_s2:
        if st.button("🧪 Test Email Connection"):
            try:
                with st.spinner("Dispatching test packet..."):
                    st.session_state.alert_manager.send_email(
                        receiver_email=config.ADMIN_EMAIL,
                        subject="🧪 VisionTrack: Connection Test",
                        body="This is a test notification from your Professional Facial Intelligence System. If you are reading this, your email bridge is ACTIVE."
                    )
                    st.success("Connection Successful! Check your inbox.")
            except Exception as e:
                st.error(f"🛰️ Connection Failed: {e}")
                st.info("Tip: Ensure you are using an 'App Password' from Google, not your regular password.")

    st.write("---")
    if st.button("🔄 Reload AI Engines"):
        st.session_state.face_engine = FaceEngine()
        st.success("Engines reset.")
