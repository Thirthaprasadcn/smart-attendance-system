import cv2
import torch
import numpy as np
from ultralytics import YOLO
from facenet_pytorch import InceptionResnetV1
from deep_sort_realtime.deepsort_tracker import DeepSort
import os

class FaceEngine:
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # YOLOv8 for face detection
        # Note: In a real world case, you would use a face-specific YOLO model like yolov8n-face.pt
        # Here we use the standard yolov8n.pt as a base for detection
        self.detector = YOLO('yolov8n.pt') 
        
        # FaceNet for embeddings
        self.recognizer = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        
        # DeepSORT Tracker
        self.tracker = DeepSort(max_age=30, n_init=3, nms_max_overlap=1.0, max_cosine_distance=0.2)
        
    def get_faces(self, frame):
        # YOLO detection
        results = self.detector.predict(frame, conf=0.5, verbose=False)[0]
        
        # We'll filter for people (class 0) or use a face model if available
        # For this setup, we treat the bounding box as the face area
        boxes = results.boxes.xyxy.cpu().numpy()
        
        # Prepare for DeepSORT
        # format: [[x, y, w, h], confidence, class]
        detections = []
        for box in boxes:
            x1, y1, x2, y2 = box
            w, h = x2 - x1, y2 - y1
            detections.append([[x1, y1, w, h], 0.9, 0])
            
        tracks = self.tracker.update_tracks(detections, frame=frame)
        
        faces = []
        for track in tracks:
            if not track.is_confirmed():
                continue
            
            track_id = track.track_id
            ltrb = track.to_ltrb()
            x1, y1, x2, y2 = map(int, ltrb)
            
            # Clip and extract
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)
            
            face_img = frame[y1:y2, x1:x2]
            if face_img.size == 0:
                continue
                
            faces.append({
                'box': (x1, y1, x2, y2),
                'id': track_id,
                'image': face_img
            })
            
        return faces

    def get_embedding(self, face_img):
        try:
            # Preprocess face image for FaceNet
            face_img = cv2.resize(face_img, (160, 160))
            face_img = face_img.astype(np.float32)
            face_img = face_img.transpose((2, 0, 1)) # HWC to CHW
            face_img = (face_img - 127.5) / 128.0 # Normalize
            face_tensor = torch.tensor(face_img).to(self.device).unsqueeze(0)
            
            with torch.no_grad():
                embedding = self.recognizer(face_tensor).cpu().numpy().flatten()
            return embedding
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return None

    def compare_faces(self, embedding, known_embeddings, threshold=0.8):
        if not known_embeddings or embedding is None:
            return None, 1.0
            
        distances = [np.linalg.norm(embedding - ke) for ke in known_embeddings]
        min_dist = min(distances)
        if min_dist < threshold:
            index = distances.index(min_dist)
            return index, min_dist
        return None, min_dist
