import json
import os
import numpy as np

class JSONPersonnelManager:
    """A lightweight JSON-based manager to replace SQL database."""
    def __init__(self, filename='personnel.json'):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump([], f)

    def _load(self):
        with open(self.filename, 'r') as f:
            return json.load(f)

    def _save(self, data):
        with open(self.filename, 'w') as f:
            json.dump(data, f, indent=4)

    def add_person(self, emp_id, name, dept, email, encoding):
        data = self._load()
        # Convert numpy to list for JSON
        encoding_list = encoding.tolist() if isinstance(encoding, np.ndarray) else encoding
        
        # Check if exists
        for p in data:
            if p['id'] == emp_id:
                p['face_encoding'] = encoding_list
                p['name'] = name
                self._save(data)
                return
        
        data.append({
            'id': emp_id,
            'name': name,
            'dept': dept,
            'email': email,
            'face_encoding': encoding_list
        })
        self._save(data)

    def update_person_encoding(self, emp_id, encoding):
        data = self._load()
        encoding_list = encoding.tolist() if isinstance(encoding, np.ndarray) else encoding
        for p in data:
            if p['id'] == emp_id:
                p['face_encoding'] = encoding_list
                break
        self._save(data)

    def get_all_personnel(self):
        data = self._load()
        # Convert back to numpy-like for app
        for p in data:
            p['face_encoding'] = np.array(p['face_encoding'])
        return data

    def delete_person(self, emp_id):
        data = self._load()
        data = [p for p in data if p['id'] != emp_id]
        self._save(data)
