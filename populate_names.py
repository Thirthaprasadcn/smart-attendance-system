from json_manager import JSONPersonnelManager
import config
import numpy as np

historical_figures = [
    "Mahatma Gandhi", "Bhagat Singh", "Subhas Chandra Bose", "Sardar Vallabhbhai Patel",
    "Jawaharlal Nehru", "Rani Lakshmi Bai", "Chandra Shekhar Azad", "Bal Gangadhar Tilak",
    "Lala Lajpat Rai", "Mangal Pandey", "Sarojini Naidu", "Ram Prasad Bismil",
    "Bipin Chandra Pal", "Khudiram Bose", "Tantia Tope", "Sukhdev Thapar",
    "Shivaram Rajguru", "Dr. Rajendra Prasad", "Ashfaqulla Khan", "Begum Hazrat Mahal"
]

def pre_populate():
    # Use the new JSON manager
    db = JSONPersonnelManager()
    
    # Dummy embedding (placeholder)
    dummy_enc = np.zeros(512)
    
    print("--- Pre-populating historical archive (JSON) ---")
    count = 0
    for name in historical_figures:
        try:
            emp_id = f"HIST_{name.replace(' ', '_').upper()}"
            email = f"{name.lower().replace(' ', '.')}@history.in"
            # Add to JSON
            db.add_person(emp_id, name, "Historical Leader", email, dummy_enc)
            print(f"Added: {name}")
            count += 1
        except Exception as e:
            print(f"Error {name}: {e}")
            
    print(f"DONE! Added {count} profiles to personnel.json.")

if __name__ == "__main__":
    pre_populate()

if __name__ == "__main__":
    pre_populate()
