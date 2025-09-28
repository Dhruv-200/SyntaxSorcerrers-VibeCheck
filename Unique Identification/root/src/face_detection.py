import cv2
import numpy as np
import os
import pickle
from datetime import datetime

class StudentFaceRecognition:
    def __init__(self):
        # Initialize face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
        # Initialize face recognition
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.face_recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        # Student database
        self.students = {}
        self.student_id_counter = 1
        self.attendance_log = []
        
        # Load existing data if available
        self.load_student_data()
    
    def detect_faces(self, frame):
        """Detect faces in the frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces, gray
    
    def recognize_student(self, face_roi, gray_face):
        """Recognize a student from face ROI"""
        try:
            # Resize face to standard size for recognition
            face_resized = cv2.resize(gray_face, (100, 100))
            
            # Try to recognize the face
            label, confidence = self.recognizer.predict(face_resized)
            
            # If confidence is good, return student info
            if confidence < 100:  # Lower confidence = better match
                if label in self.students:
                    return self.students[label], confidence
            else:
                # Unknown face - assign new student ID
                student_id = f"Student_{self.student_id_counter}"
                self.students[self.student_id_counter] = {
                    'id': student_id,
                    'name': student_id,
                    'first_seen': datetime.now(),
                    'face_samples': []
                }
                self.student_id_counter += 1
                return self.students[self.student_id_counter - 1], confidence
                
        except Exception as e:
            print(f"Recognition error: {e}")
        
        return None, 999
    
    def add_face_sample(self, student_id, face_roi):
        """Add a face sample for training"""
        if student_id in self.students:
            self.students[student_id]['face_samples'].append(face_roi)
    
    def train_recognizer(self):
        """Train the face recognizer with collected samples"""
        if not self.students:
            return
        
        faces = []
        labels = []
        
        for student_id, student_data in self.students.items():
            for face_sample in student_data['face_samples']:
                faces.append(face_sample)
                labels.append(student_id)
        
        if faces:
            self.recognizer.train(faces, np.array(labels))
            self.save_student_data()
    
    def process_frame(self, frame):
        """Process frame for face detection and recognition"""
        faces, gray = self.detect_faces(frame)
        current_students = set()
        
        for (x, y, w, h) in faces:
            # Extract face ROI
            face_roi = gray[y:y+h, x:x+w]
            
            # Recognize student
            student_info, confidence = self.recognize_student(face_roi, face_roi)
            
            if student_info and confidence < 80:  # Good match
                student_id = student_info['id']
                current_students.add(student_id)
                
                # Draw rectangle and label
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"{student_id}", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Conf: {confidence:.1f}", (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            else:
                # Unknown face - draw in red
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # Add face sample for future recognition
                if len(self.students) < 50:  # Limit number of students
                    student_id = f"Student_{self.student_id_counter}"
                    self.students[self.student_id_counter] = {
                        'id': student_id,
                        'name': student_id,
                        'first_seen': datetime.now(),
                        'face_samples': [face_roi]
                    }
                    self.student_id_counter += 1
        
        # Update attendance
        self.update_attendance(current_students)
        
        # Display student count
        cv2.putText(frame, f"Students Present: {len(current_students)}", 
                   (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        
        # Display total known students
        cv2.putText(frame, f"Total Known: {len(self.students)}", 
                   (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        
        return frame
    
    def update_attendance(self, current_students):
        """Update attendance log"""
        timestamp = datetime.now()
        for student_id in current_students:
            self.attendance_log.append({
                'student_id': student_id,
                'timestamp': timestamp,
                'present': True
            })
    
    def save_student_data(self):
        """Save student data to file"""
        data = {
            'students': self.students,
            'student_id_counter': self.student_id_counter,
            'attendance_log': self.attendance_log
        }
        
        with open('student_data.pkl', 'wb') as f:
            pickle.dump(data, f)
    
    def load_student_data(self):
        """Load student data from file"""
        if os.path.exists('student_data.pkl'):
            try:
                with open('student_data.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.students = data.get('students', {})
                    self.student_id_counter = data.get('student_id_counter', 1)
                    self.attendance_log = data.get('attendance_log', [])
            except Exception as e:
                print(f"Error loading student data: {e}")
    
    def get_attendance_summary(self):
        """Get attendance summary"""
        if not self.attendance_log:
            return "No attendance data available"
        
        # Count unique students
        unique_students = set()
        for entry in self.attendance_log:
            unique_students.add(entry['student_id'])
        
        return f"Total unique students detected: {len(unique_students)}"

def test_face_detection():
    """Test face detection on Lecture1.mp4"""
    face_recognition = StudentFaceRecognition()
    
    cap = cv2.VideoCapture("data/Lecture1.mp4")
    
    if not cap.isOpened():
        print("Error: Could not open Lecture1.mp4")
        return
    
    print("Starting face detection and recognition...")
    print("Press 'q' to quit, 'ESC' to exit")
    print("Green boxes = Recognized students")
    print("Red boxes = Unknown faces")
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video")
            break
        
        # Process frame
        output = face_recognition.process_frame(frame)
        
        # Show result
        cv2.imshow("Student Face Recognition", output)
        
        # Train recognizer every 100 frames
        if frame_count % 100 == 0 and frame_count > 0:
            face_recognition.train_recognizer()
            print(f"Trained recognizer at frame {frame_count}")
        
        frame_count += 1
        
        key = cv2.waitKey(30)
        if key == ord('q') or key == 27:
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Save final data
    face_recognition.save_student_data()
    
    # Print summary
    print("\n" + "="*50)
    print("ATTENDANCE SUMMARY")
    print("="*50)
    print(face_recognition.get_attendance_summary())
    print(f"Total frames processed: {frame_count}")
    print(f"Total students in database: {len(face_recognition.students)}")
    
    # Show individual student info
    for student_id, student_data in face_recognition.students.items():
        print(f"Student {student_id}: {student_data['name']} (First seen: {student_data['first_seen']})")

if __name__ == "__main__":
    test_face_detection()
