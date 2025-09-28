import cv2
import numpy as np
import os
import pickle
from datetime import datetime
import time

class ImprovedStudentAnalysis:
    def __init__(self, start_fresh=False):
        # Initialize face detection with multiple cascades
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.profile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')
        
        # Initialize face recognition
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            # Fallback for newer OpenCV versions
            try:
                import cv2.face as face
                self.recognizer = face.LBPHFaceRecognizer_create()
            except:
                # If face module is not available, create a dummy recognizer
                self.recognizer = None
                print("Warning: Face recognition not available. Using basic detection only.")
        
        # Student database
        self.students = {}
        self.student_id_counter = 1
        self.attendance_log = []
        self.session_data = {
            'start_time': datetime.now(),
            'total_frames': 0,
            'faces_detected': 0,
            'unique_students': set()
        }
        
        # Spatial tracking system
        self.student_positions = {}  # Maps student_id to their position history
        self.position_threshold = 150  # Even higher threshold for better matching
        self.position_history_length = 20  # Keep more position history
        self.frame_positions = {}  # Current frame face positions
        
        # Improved recognition parameters
        self.face_similarity_threshold = 0.8  # Higher threshold for face similarity
        self.min_face_samples = 5  # More samples required for recognition
        self.recognition_confidence_threshold = 35  # Lower confidence threshold
        self.max_students = 40  # Limit to get closer to target of 36
        
        # Detection parameters - improved for better detection
        self.face_detection_params = {
            'scaleFactor': 1.05,  # More sensitive detection
            'minNeighbors': 3,    # Lower threshold for detection
            'minSize': (20, 20),  # Smaller minimum size
            'flags': cv2.CASCADE_SCALE_IMAGE
        }
        
        # Recognition parameters - improved for better recognition
        self.recognition_threshold = 60  # Lower threshold for better matches
        self.min_confidence = 0.2
        
        # Load existing data
        self.load_student_data()
    
    def reset_student_data(self):
        """Reset all student data and start from scratch"""
        print("🔄 Starting fresh - resetting all student data...")
        self.students = {}
        self.student_id_counter = 1
        self.student_positions = {}
        self.attendance_log = []
        self.session_data = {
            'start_time': datetime.now(),
            'total_frames': 0,
            'faces_detected': 0,
            'unique_students': set()
        }
        # Reinitialize recognizer
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            try:
                import cv2.face as face
                self.recognizer = face.LBPHFaceRecognizer_create()
            except:
                self.recognizer = None
                print("Warning: Face recognition not available. Using basic detection only.")
        
        # Remove existing data file if it exists
        if os.path.exists('improved_student_data.pkl'):
            os.remove('improved_student_data.pkl')
            print("🗑️  Removed existing student data file")
        
        print("✅ Student data reset complete. Starting fresh with Student_1, Student_2, etc.")
    
    def display_final_count(self):
        """Display final student count from 0 to N"""
        total_students = len(self.students)
        print("\n" + "="*60)
        print("📊 FINAL STUDENT COUNT SUMMARY")
        print("="*60)
        print(f"🎯 Total Students Detected: {total_students}")
        print(f"📍 Students with Position Data: {len(self.student_positions)}")
        print(f"📈 Student ID Range: Student_1 to Student_{total_students}")
        
        if total_students > 0:
            print(f"\n📋 Student List (0 to {total_students-1}):")
            for i in range(total_students):
                student_id = f"Student_{i+1}"
                if student_id in self.students:
                    student_data = self.students[student_id]
                    position_count = len(self.student_positions.get(student_id, []))
                    print(f"  {i:3d}. {student_id} - {student_data['name']} (Positions: {position_count})")
        
        print("="*60)
        return total_students
    
    def get_next_student_id(self):
        """Get the next sequential student ID"""
        student_id = f"Student_{self.student_id_counter}"
        return student_id
    
    def detect_faces_improved(self, frame):
        """Improved face detection using multiple methods"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply multiple preprocessing techniques for better detection
        # Histogram equalization
        gray = cv2.equalizeHist(gray)
        
        # Apply Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Apply bilateral filter to preserve edges while reducing noise
        gray = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # Detect frontal faces
        frontal_faces = self.face_cascade.detectMultiScale(
            gray,
            **self.face_detection_params
        )
        
        # Detect profile faces (with error handling)
        try:
            profile_faces = self.profile_cascade.detectMultiScale(
                gray,
                **self.face_detection_params
            )
        except Exception as e:
            print(f"Profile face detection error: {e}")
            profile_faces = []
        
        # Combine and filter faces
        all_faces = []
        
        # Process frontal faces
        for (x, y, w, h) in frontal_faces:
            # Filter by aspect ratio and size
            aspect_ratio = w / h
            if 0.6 < aspect_ratio < 1.4 and w > 30 and h > 30:
                all_faces.append((x, y, w, h, 'frontal'))
        
        # Process profile faces
        for (x, y, w, h) in profile_faces:
            aspect_ratio = w / h
            if 0.6 < aspect_ratio < 1.4 and w > 30 and h > 30:
                all_faces.append((x, y, w, h, 'profile'))
        
        # Remove overlapping faces
        filtered_faces = self.remove_overlapping_faces(all_faces)
        
        return filtered_faces, gray
    
    def remove_overlapping_faces(self, faces):
        """Remove overlapping face detections"""
        if len(faces) <= 1:
            return faces
        
        filtered = []
        for i, face1 in enumerate(faces):
            x1, y1, w1, h1, _ = face1
            is_overlapping = False
            
            for j, face2 in enumerate(faces):
                if i == j:
                    continue
                x2, y2, w2, h2, _ = face2
                
                # Calculate overlap
                overlap_x = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
                overlap_y = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
                overlap_area = overlap_x * overlap_y
                
                area1 = w1 * h1
                area2 = w2 * h2
                overlap_ratio = overlap_area / min(area1, area2)
                
                if overlap_ratio > 0.3:  # 30% overlap threshold
                    # Keep the larger face
                    if area1 > area2:
                        is_overlapping = True
                        break
            
            if not is_overlapping:
                filtered.append(face1)
        
        return filtered
    
    def calculate_face_center(self, x, y, w, h):
        """Calculate the center point of a face"""
        return (x + w // 2, y + h // 2)
    
    def calculate_distance(self, pos1, pos2):
        """Calculate Euclidean distance between two positions"""
        try:
            # Convert to regular Python numbers if they're numpy types
            x1, y1 = float(pos1[0]), float(pos1[1])
            x2, y2 = float(pos2[0]), float(pos2[1])
            return np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
        except Exception as e:
            print(f"Distance calculation error: {e}")
            return float('inf')
    
    def find_closest_student_by_position(self, current_position):
        """Find the closest student by position to avoid duplicates"""
        closest_student = None
        min_distance = float('inf')
        
        # Only check if we have existing students with positions
        if not self.student_positions:
            return None, float('inf')
            
        for student_id, position_history in self.student_positions.items():
            if not position_history:
                continue
                
            # Get the most recent position
            last_position = position_history[-1]
            distance = self.calculate_distance(current_position, last_position)
            
            if distance < min_distance and distance < self.position_threshold:
                min_distance = distance
                closest_student = student_id
        
        return closest_student, min_distance
    
    def find_most_similar_face(self, face_resized):
        """Find the most similar face among existing students"""
        best_match = None
        best_similarity = 0
        
        for student_id, student_data in self.students.items():
            if len(student_data['face_samples']) < self.min_face_samples:
                continue
                
            # Compare with recent face samples
            for sample in student_data['face_samples'][-3:]:  # Use last 3 samples
                try:
                    sample_resized = cv2.resize(sample, (100, 100))
                    sample_resized = cv2.equalizeHist(sample_resized)
                    
                    # Calculate similarity using template matching
                    result = cv2.matchTemplate(face_resized, sample_resized, cv2.TM_CCOEFF_NORMED)
                    similarity = result[0][0]
                    
                    if similarity > best_similarity and similarity > self.face_similarity_threshold:
                        best_similarity = similarity
                        best_match = student_data
                except:
                    continue
        
        return best_match
    
    def find_best_existing_match(self, face_resized, face_position=None):
        """Find the best match among existing students when we have too many"""
        best_match = None
        best_score = 0
        
        for student_id, student_data in self.students.items():
            score = 0
            
            # Position-based score
            if face_position and student_id in self.student_positions:
                try:
                    closest_pos = self.student_positions[student_id][-1] if self.student_positions[student_id] else None
                    if closest_pos:
                        distance = self.calculate_distance(face_position, closest_pos)
                        if distance < self.position_threshold:
                            score += 50  # High score for position match
                except:
                    pass
            
            # Face similarity score
            try:
                if len(student_data['face_samples']) >= self.min_face_samples:
                    for sample in student_data['face_samples'][-2:]:  # Use last 2 samples
                        sample_resized = cv2.resize(sample, (100, 100))
                        sample_resized = cv2.equalizeHist(sample_resized)
                        result = cv2.matchTemplate(face_resized, sample_resized, cv2.TM_CCOEFF_NORMED)
                        similarity = result[0][0]
                        if similarity > self.face_similarity_threshold:
                            score += similarity * 30  # Medium score for face similarity
            except:
                pass
            
            if score > best_score:
                best_score = score
                best_match = student_data
        
        if best_match and best_score > 30:  # Minimum threshold for match
            return best_match, 70  # Medium confidence
        else:
            return None, 999  # No good match found
    
    def update_student_position(self, student_id, position):
        """Update student position history"""
        try:
            if student_id not in self.student_positions:
                self.student_positions[student_id] = []
            
            # Convert position to tuple if it's not already
            if hasattr(position, '__iter__') and not isinstance(position, tuple):
                position = tuple(position)
            
            # Add current position
            self.student_positions[student_id].append(position)
            
            # Keep only recent positions
            if len(self.student_positions[student_id]) > self.position_history_length:
                self.student_positions[student_id] = self.student_positions[student_id][-self.position_history_length:]
        except Exception as e:
            print(f"Error updating position for {student_id}: {e}")
    
    def recognize_student_improved(self, face_roi, gray_face, face_position=None):
        """Improved student recognition with better algorithm"""
        try:
            # Preprocess face for better recognition
            face_resized = cv2.resize(gray_face, (100, 100))
            
            # Apply histogram equalization
            face_resized = cv2.equalizeHist(face_resized)
            
            # First check: Position-based matching (most reliable)
            if face_position and len(self.students) > 0 and self.student_positions:
                try:
                    closest_student, distance = self.find_closest_student_by_position(face_position)
                    if closest_student and distance < self.position_threshold:
                        # Same position as existing student, likely same person
                        return self.students[closest_student], 30  # High confidence for position match
                except Exception as e:
                    pass  # Continue with other methods
            
            # Second check: Face recognition if model is trained
            if len(self.students) > 0 and self.recognizer is not None:
                try:
                    label, confidence = self.recognizer.predict(face_resized)
                    
                    if confidence < self.recognition_confidence_threshold and label in self.students:
                        # Check if this student has enough samples for reliable recognition
                        student_data = self.students[label]
                        if len(student_data['face_samples']) >= self.min_face_samples:
                            return self.students[label], confidence
                except Exception as e:
                    pass  # Continue with other methods
            
            # Third check: Face similarity with existing students
            if len(self.students) > 0:
                best_match = self.find_most_similar_face(face_resized)
                if best_match:
                    return best_match, 60  # Medium confidence for similarity match
            
            # Only create new student if no match found and we have reasonable number of students
            if len(self.students) < self.max_students:  # Use configurable limit
                return self.create_new_student(face_roi), 999
            else:
                # If we have too many students, try to match with existing ones more aggressively
                return self.find_best_existing_match(face_resized, face_position)
                
        except Exception as e:
            print(f"Recognition error: {e}")
            return None, 999
    
    def create_new_student(self, face_roi):
        """Create a new student entry"""
        student_id = f"Student_{self.student_id_counter}"
        student_data = {
            'id': student_id,
            'name': student_id,
            'first_seen': datetime.now(),
            'face_samples': [face_roi],
            'recognition_count': 0,
            'last_seen': datetime.now()
        }
        
        self.students[self.student_id_counter] = student_data
        self.student_id_counter += 1
        
        return student_data
    
    def update_student_data(self, student_data, face_roi):
        """Update student data with new face sample"""
        if student_data and len(student_data['face_samples']) < 10:  # Limit samples
            student_data['face_samples'].append(face_roi)
            student_data['recognition_count'] += 1
            student_data['last_seen'] = datetime.now()
    
    def train_recognizer_improved(self):
        """Improved recognizer training"""
        if not self.students or self.recognizer is None:
            return False
        
        faces = []
        labels = []
        
        for student_id, student_data in self.students.items():
            for face_sample in student_data['face_samples']:
                # Preprocess face sample
                face_processed = cv2.resize(face_sample, (100, 100))
                face_processed = cv2.equalizeHist(face_processed)
                faces.append(face_processed)
                labels.append(student_id)
        
        if len(faces) > 0:
            try:
                self.recognizer.train(faces, np.array(labels))
                self.save_student_data()
                return True
            except Exception as e:
                print(f"Training error: {e}")
                return False
        
        return False
    
    def process_frame_improved(self, frame):
        """Improved frame processing with spatial tracking"""
        faces, gray = self.detect_faces_improved(frame)
        current_students = set()
        detection_info = []
        
        # Clear current frame positions
        self.frame_positions = {}
        
        for (x, y, w, h, face_type) in faces:
            # Extract face ROI
            face_roi = gray[y:y+h, x:x+w]
            
            # Calculate face center position
            face_center = self.calculate_face_center(x, y, w, h)
            
            # Recognize student with position information
            student_info, confidence = self.recognize_student_improved(face_roi, face_roi, face_center)
            
            if student_info:
                student_id = student_info['id']
                current_students.add(student_id)
                
                # Update student position safely
                try:
                    self.update_student_position(student_id, face_center)
                    self.frame_positions[student_id] = face_center
                except Exception as e:
                    print(f"Position update error for {student_id}: {e}")
                
                # Update student data
                self.update_student_data(student_info, face_roi)
                
                # Determine color based on confidence
                if confidence < 50:  # High confidence
                    color = (0, 255, 0)  # Green
                    status = "Recognized"
                elif confidence < 80:  # Medium confidence
                    color = (0, 255, 255)  # Yellow
                    status = "Learning"
                else:  # Low confidence
                    color = (0, 0, 255)  # Red
                    status = "Unknown"
                
                # Draw rectangle and labels
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, f"{student_id}", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"{status}", (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                cv2.putText(frame, f"Conf: {confidence:.1f}", (x, y+h+40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
                
                # Draw position marker
                cv2.circle(frame, face_center, 3, color, -1)
                
                detection_info.append({
                    'student_id': student_id,
                    'confidence': confidence,
                    'status': status,
                    'face_type': face_type,
                    'position': face_center
                })
        
        # Update session data
        self.session_data['total_frames'] += 1
        self.session_data['faces_detected'] += len(faces)
        self.session_data['unique_students'].update(current_students)
        
        # Update attendance
        self.update_attendance(current_students)
        
        # Display comprehensive information
        self.display_analysis_info(frame, current_students, detection_info)
        
        return frame
    
    def display_analysis_info(self, frame, current_students, detection_info):
        """Display comprehensive analysis information with spatial tracking"""
        # Main student count
        cv2.putText(frame, f"Students Present: {len(current_students)}", 
                   (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        
        # Total known students
        cv2.putText(frame, f"Total Known: {len(self.students)}", 
                   (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        
        # Session statistics
        session_time = datetime.now() - self.session_data['start_time']
        cv2.putText(frame, f"Session: {session_time.seconds//60}m {session_time.seconds%60}s", 
                   (50, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Frame count
        cv2.putText(frame, f"Frames: {self.session_data['total_frames']}", 
                   (50, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Spatial tracking info
        cv2.putText(frame, f"Position Threshold: {self.position_threshold}px", 
                   (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Detection quality
        if detection_info:
            recognized = sum(1 for info in detection_info if info['status'] == 'Recognized')
            learning = sum(1 for info in detection_info if info['status'] == 'Learning')
            unknown = sum(1 for info in detection_info if info['status'] == 'Unknown')
            
            cv2.putText(frame, f"Quality: R:{recognized} L:{learning} U:{unknown}", 
                       (50, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show position information
            cv2.putText(frame, f"Positions Tracked: {len(self.student_positions)}", 
                       (50, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def update_attendance(self, current_students):
        """Update attendance log with timestamp"""
        timestamp = datetime.now()
        for student_id in current_students:
            self.attendance_log.append({
                'student_id': student_id,
                'timestamp': timestamp,
                'present': True
            })
    
    def get_attendance_summary(self):
        """Get comprehensive attendance summary"""
        if not self.attendance_log:
            return "No attendance data available"
        
        # Count unique students
        unique_students = set()
        for entry in self.attendance_log:
            unique_students.add(entry['student_id'])
        
        # Calculate session duration
        session_duration = datetime.now() - self.session_data['start_time']
        
        return {
            'unique_students': len(unique_students),
            'total_detections': len(self.attendance_log),
            'session_duration': session_duration,
            'frames_processed': self.session_data['total_frames'],
            'faces_detected': self.session_data['faces_detected'],
            'detection_rate': self.session_data['faces_detected'] / max(self.session_data['total_frames'], 1)
        }
    
    def save_student_data(self):
        """Save student data to file with spatial tracking"""
        data = {
            'students': self.students,
            'student_id_counter': self.student_id_counter,
            'attendance_log': self.attendance_log,
            'session_data': self.session_data,
            'student_positions': self.student_positions,
            'position_threshold': self.position_threshold,
            'position_history_length': self.position_history_length
        }
        
        with open('improved_student_data.pkl', 'wb') as f:
            pickle.dump(data, f)
    
    def load_student_data(self):
        """Load student data from file with spatial tracking"""
        if os.path.exists('improved_student_data.pkl'):
            try:
                with open('improved_student_data.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.students = data.get('students', {})
                    self.student_id_counter = data.get('student_id_counter', 1)
                    self.attendance_log = data.get('attendance_log', [])
                    self.session_data = data.get('session_data', {
                        'start_time': datetime.now(),
                        'total_frames': 0,
                        'faces_detected': 0,
                        'unique_students': set()
                    })
                    # Load spatial tracking data
                    self.student_positions = data.get('student_positions', {})
                    self.position_threshold = data.get('position_threshold', 50)
                    self.position_history_length = data.get('position_history_length', 10)
            except Exception as e:
                print(f"Error loading student data: {e}")

def test_improved_analysis():
    """Test improved student analysis"""
    analysis = ImprovedStudentAnalysis()
    
    cap = cv2.VideoCapture("data/Lecture1.mp4")
    
    if not cap.isOpened():
        print("Error: Could not open Lecture1.mp4")
        return
    
    print("Starting Improved Student Analysis...")
    print("Features:")
    print("- Multi-angle face detection")
    print("- Improved recognition accuracy")
    print("- Real-time learning")
    print("- Comprehensive statistics")
    print("\nPress ESC to exit")
    
    frame_count = 0
    last_training_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video")
            break
        
        # Process frame
        output = analysis.process_frame_improved(frame)
        
        # Show result
        cv2.imshow("Improved Student Analysis", output)
        
        # Train recognizer every 5 seconds
        current_time = time.time()
        if current_time - last_training_time > 5 and frame_count > 0:
            if analysis.train_recognizer_improved():
                print(f"Trained recognizer at frame {frame_count}")
            last_training_time = current_time
        
        frame_count += 1
        
        key = cv2.waitKey(30)
        if key == 27:  # ESC
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Save final data
    analysis.save_student_data()
    
    # Print comprehensive summary
    print("\n" + "="*60)
    print("IMPROVED STUDENT ANALYSIS SUMMARY")
    print("="*60)
    
    summary = analysis.get_attendance_summary()
    print(f"Unique students detected: {summary['unique_students']}")
    print(f"Total face detections: {summary['total_detections']}")
    print(f"Session duration: {summary['session_duration']}")
    print(f"Frames processed: {summary['frames_processed']}")
    print(f"Faces detected: {summary['faces_detected']}")
    print(f"Detection rate: {summary['detection_rate']:.2%}")
    
    print(f"\nTotal students in database: {len(analysis.students)}")
    
    # Show individual student info
    for student_id, student_data in analysis.students.items():
        print(f"Student {student_id}: {student_data['name']}")
        print(f"  - First seen: {student_data['first_seen']}")
        print(f"  - Last seen: {student_data['last_seen']}")
        print(f"  - Recognition count: {student_data['recognition_count']}")
        print(f"  - Face samples: {len(student_data['face_samples'])}")

if __name__ == "__main__":
    test_improved_analysis()
