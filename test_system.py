import cv2
import torch
import numpy as np
from face_engine import FaceEngine
from db_utils import DBManager
import config

def test_system():
    print("🔍 Testing Smart Attendance System Components...")
    
    # 1. Test Database
    print("\n--- Testing Database ---")
    try:
        db = DBManager(use_sqlite=True)
        print("✅ SQLite Connection: Success")
        employees = db.get_all_employees()
        print(f"✅ Fetch Employees: Success ({len(employees)} found)")
    except Exception as e:
        print(f"❌ Database Test Failed: {e}")

    # 2. Test Face Engine
    print("\n--- Testing AI Models ---")
    try:
        engine = FaceEngine()
        print(f"✅ Face Engine Init: Success (Using {engine.device})")
        
        # Create a dummy image for testing
        dummy_img = np.zeros((300, 300, 3), dtype=np.uint8)
        faces = engine.get_faces(dummy_img)
        print("✅ Face Detection Run: Success")
    except Exception as e:
        print(f"❌ AI Models Test Failed: {e}")

    # 3. Test OpenCV
    print("\n--- Testing Camera Access ---")
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Camera Access: Success")
            cap.release()
        else:
            print("⚠️ Camera Access: Failed (Camera might be in use or not connected)")
    except Exception as e:
        print(f"❌ Camera Test Failed: {e}")

    print("\n✨ Test completed!")

if __name__ == "__main__":
    test_system()
