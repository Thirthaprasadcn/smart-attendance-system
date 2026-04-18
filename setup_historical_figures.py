import os
import requests
import cv2
import numpy as np
import torch
from face_engine import FaceEngine
from db_utils import DBManager
import config

import time

# List of historical figures and their stable thumbnail URLs
historical_data = {
    "Mahatma Gandhi": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7a/Mohandas_K._Gandhi%2C_portrait.jpg/500px-Mohandas_K._Gandhi%2C_portrait.jpg",
    "Bhagat Singh": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Portrait_photograph_of_Bhagat_Singh%2C_1929.jpg/500px-Portrait_photograph_of_Bhagat_Singh%2C_1929.jpg",
    "Subhas Chandra Bose": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Subhas_Chandra_Bose_1940.jpg/500px-Subhas_Chandra_Bose_1940.jpg",
    "Sardar Vallabhbhai Patel": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Sardar_patel_%28cropped%29.jpg/500px-Sardar_patel_%28cropped%29.jpg",
    "Jawaharlal Nehru": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Portrait_of_Jawaharlal_Nehru.jpg/500px-Portrait_of_Jawaharlal_Nehru.jpg",
    "Rani Lakshmi Bai": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Rani_Lakshmibai_contemporary_portrait.jpg/500px-Rani_Lakshmibai_contemporary_portrait.jpg",
    "Chandra Shekhar Azad": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Chandrasekhar_azad.jpg/500px-Chandrasekhar_azad.jpg",
    "Bal Gangadhar Tilak": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Bal_Gangadhar_Tilak.jpg/500px-Bal_Gangadhar_Tilak.jpg",
    "Lala Lajpat Rai": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/86/Lala_Lajpat_Rai_1908.jpg/500px-Lala_Lajpat_Rai_1908.jpg",
    "Mangal Pandey": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/62/Mangal_Pandey.jpg/500px-Mangal_Pandey.jpg",
    "Sarojini Naidu": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/Sarojini_Naidu.jpg/500px-Sarojini_Naidu.jpg",
    "Ram Prasad Bismil": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Pandit_Ram_Prasad_Bismil.jpg/500px-Pandit_Ram_Prasad_Bismil.jpg",
    "Bipin Chandra Pal": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Bipin-Chandra-Pal.jpg/500px-Bipin-Chandra-Pal.jpg",
    "Khudiram Bose": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Khudiram_Bose.jpg/500px-Khudiram_Bose.jpg",
    "Tantia Tope": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Tatya_Tope_portrait.jpg/500px-Tatya_Tope_portrait.jpg",
    "Sukhdev Thapar": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/eb/Martyr_Sukhdev_Thapar.jpg/500px-Martyr_Sukhdev_Thapar.jpg",
    "Shivaram Rajguru": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Shivaram_Rajguru.jpg/500px-Shivaram_Rajguru.jpg",
    "Dr. Rajendra Prasad": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/45/Black_and_white_portrait_photograph_of_Rajendra_Prasad_presented_to_the_US.jpg/500px-Black_and_white_portrait_photograph_of_Rajendra_Prasad_presented_to_the_US.jpg",
    "Ashfaqulla Khan": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Ashfaq_Ulla_Khan_%282%29.JPG/500px-Ashfaq_Ulla_Khan_%282%29.JPG",
    "Begum Hazrat Mahal": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/df/Begum_hazrat_mahal.jpg/500px-Begum_hazrat_mahal.jpg"
}

def download_image(name, url):
    try:
        time.sleep(1) # Be gentle with Wikimedia
        headers = {'User-Agent': 'VisionTrack_Bot/1.0 (Educational Project; mailto:admin@visiontrack.ai)'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            filename = f"temp_{name.replace(' ', '_')}.jpg"
            with open(filename, 'wb') as f:
                f.write(response.content)
            return filename
        else:
            print(f"Server returned {response.status_code} for {name}")
    except Exception as e:
        print(f"Failed to download {name}: {e}")
    return None

def setup():
    print("🚀 Initializing Professional Historical Data Injection...")
    
    # Init Engine and DB
    engine = FaceEngine()
    db = DBManager(
        host=config.MYSQL_CONFIG['host'],
        user=config.MYSQL_CONFIG['user'],
        password=config.MYSQL_CONFIG['password'],
        database=config.MYSQL_CONFIG['database'],
        use_sqlite=config.USE_SQLITE
    )
    
    success_count = 0
    
    for name, url in historical_data.items():
        print(f"🔍 Processing: {name}...")
        
        filepath = download_image(name, url)
        if not filepath:
            continue
            
        try:
            # Read image
            image = cv2.imread(filepath)
            if image is None:
                print(f"Error reading image for {name}")
                continue
                
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Use YOLO to find face
            faces = engine.get_faces(rgb_image)
            
            if faces:
                # We take the first face found in the portrait
                face_img = faces[0]['image']
                embedding = engine.get_embedding(face_img)
                
                if embedding is not None:
                    # Register or Update DB
                    emp_id = f"HIST_{name.replace(' ', '_').upper()}"
                    email = f"{name.lower().replace(' ', '.')}@history.in"
                    
                    # We use update_employee_encoding if already exists (via populate_names) or just use if it works
                    try:
                        db.update_employee_encoding(emp_id, embedding)
                        print(f"✅ Successfully registered biometrics for {name}!")
                        success_count += 1
                    except Exception as e:
                        db.add_employee(emp_id, name, "History", email, embedding)
                        print(f"✅ Successfully added profile and biometrics for {name}!")
                        success_count += 1
                else:
                    print(f"❌ Failed to generate embedding for {name}")
            else:
                print(f"⚠️ No face detected for {name}. Historical photos can be tricky.")
                
        except Exception as e:
            print(f"❌ Error processing {name}: {e}")
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
                
    print(f"\n✨ Task Complete! Registered {success_count}/20 historical figures.")
    print("You can now show their images to the camera on the Live Kiosk to test detection.")

if __name__ == "__main__":
    setup()
