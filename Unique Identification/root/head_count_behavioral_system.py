#!/usr/bin/env python3
"""
Head Count Behavioral System
Detects total student count from first frame and tracks individual behaviors
"""

import cv2
import os
import time
import numpy as np
from datetime import datetime
from src.improved_student_analysis import ImprovedStudentAnalysis
from src.behavioral_analysis import BehavioralAnalyzer
from src.visual_annotations import VisualAnnotationRenderer

class HeadCountBehavioralSystem:
    """System that counts students from first frame and tracks behaviors"""
    
    def __init__(self):
        # Initialize core components
        self.student_analysis = ImprovedStudentAnalysis()
        self.behavior_analyzer = BehavioralAnalyzer()
        self.visual_renderer = VisualAnnotationRenderer()
        
        # Head count data
        self.total_students = 0
        self.first_frame_detected = False
        self.initial_student_positions = {}
        self.student_id_mapping = {}  # Maps detected faces to student IDs
        
        # Behavioral tracking data
        self.student_behavior_data = {}
        self.frame_number = 0
        self.last_behavior_update = 0
        self.behavior_update_interval = 5
        
        # Classroom classification
        self.current_classification = 'unknown'
        self.classification_confidence = 0.0
        self.classification_history = []
        self.last_classification_update = 0
        self.classification_update_interval = 30  # Update every 30 frames
        
        # Display settings
        self.show_annotations = True
        self.show_summary_panel = True
        self.show_head_count = True
        self.annotation_mode = 'all'
        
        # Performance tracking
        self.processing_times = []
        self.fps_counter = 0
        self.fps_start_time = time.time()
        
        print("👥 Head Count Behavioral System Initialized")
        print("Features:")
        print("✓ First frame head count detection")
        print("✓ Individual student behavior tracking")
        print("✓ Real-time visual annotations")
        print("✓ Student identification and mapping")
    
    def detect_head_count_from_first_frame(self, frame):
        """Detect total number of students from the first frame"""
        print("🔍 Analyzing first frame for head count...")
        
        # Use aggressive detection parameters for maximum coverage
        detection_params = {
            'scaleFactor': 1.02,  # Very sensitive
            'minNeighbors': 2,    # Very low threshold
            'minSize': (15, 15),  # Very small minimum size
            'flags': cv2.CASCADE_SCALE_IMAGE
        }
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply preprocessing for better detection
        gray = cv2.equalizeHist(gray)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Detect faces with multiple cascades
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        profile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')
        
        # Detect frontal faces
        frontal_faces = face_cascade.detectMultiScale(gray, **detection_params)
        
        # Detect profile faces
        profile_faces = profile_cascade.detectMultiScale(gray, **detection_params)
        
        # Combine and filter faces
        all_faces = []
        
        # Process frontal faces
        for (x, y, w, h) in frontal_faces:
            aspect_ratio = w / h
            if 0.5 < aspect_ratio < 1.5 and w > 20 and h > 20:
                all_faces.append((x, y, w, h, 'frontal'))
        
        # Process profile faces
        for (x, y, w, h) in profile_faces:
            aspect_ratio = w / h
            if 0.5 < aspect_ratio < 1.5 and w > 20 and h > 20:
                all_faces.append((x, y, w, h, 'profile'))
        
        # Remove overlapping faces
        filtered_faces = self.remove_overlapping_faces(all_faces)
        
        # Store initial positions
        self.initial_student_positions = {}
        for i, (x, y, w, h, face_type) in enumerate(filtered_faces):
            face_center = (x + w // 2, y + h // 2)
            student_id = f"Student_{i+1}"
            self.initial_student_positions[student_id] = {
                'position': face_center,
                'size': max(w, h),
                'bbox': (x, y, w, h),
                'type': face_type
            }
        
        self.total_students = len(filtered_faces)
        self.first_frame_detected = True
        
        print(f"✅ Head count detected: {self.total_students} students")
        print(f"📊 Face types: {len([f for f in filtered_faces if f[4] == 'frontal'])} frontal, "
              f"{len([f for f in filtered_faces if f[4] == 'profile'])} profile")
        
        return filtered_faces
    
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
    
    def initialize_student_behavior(self, student_id):
        """Initialize behavioral tracking for a student"""
        if student_id not in self.student_behavior_data:
            self.student_behavior_data[student_id] = self.behavior_analyzer.initialize_student_behavior(student_id)
            print(f"📊 Initialized behavior tracking for {student_id}")
    
    def update_student_behavior(self, student_id, position, face_size, face_angle):
        """Update behavioral data for a student"""
        if student_id not in self.student_behavior_data:
            self.initialize_student_behavior(student_id)
        
        behavior_data = self.student_behavior_data[student_id]
        
        # Update behavior data
        updated_behavior = self.behavior_analyzer.update_student_behavior(
            student_id, behavior_data, position, face_size, face_angle, self.frame_number
        )
        
        self.student_behavior_data[student_id] = updated_behavior
    
    def match_current_faces_to_students(self, current_faces):
        """Match current frame faces to known students with improved algorithm"""
        matched_students = {}
        unmatched_faces = []
        used_students = set()
        
        # First pass: exact position matching
        for (x, y, w, h, face_type) in current_faces:
            face_center = (x + w // 2, y + h // 2)
            face_size = max(w, h)
            
            # Find closest student by position
            best_match = None
            min_distance = float('inf')
            
            for student_id, initial_data in self.initial_student_positions.items():
                if student_id in used_students:
                    continue
                    
                initial_position = initial_data['position']
                distance = np.sqrt((face_center[0] - initial_position[0])**2 + 
                                 (face_center[1] - initial_position[1])**2)
                
                # Use size similarity as additional criteria
                size_ratio = face_size / initial_data['size']
                size_penalty = abs(1.0 - size_ratio) * 30  # Reduced penalty
                
                total_distance = distance + size_penalty
                
                if total_distance < min_distance and total_distance < 200:  # Increased threshold
                    min_distance = total_distance
                    best_match = student_id
            
            if best_match:
                matched_students[best_match] = {
                    'position': face_center,
                    'size': face_size,
                    'bbox': (x, y, w, h),
                    'type': face_type,
                    'distance': min_distance
                }
                used_students.add(best_match)
            else:
                unmatched_faces.append((x, y, w, h, face_type))
        
        # Second pass: match remaining students to closest faces
        for student_id, initial_data in self.initial_student_positions.items():
            if student_id in used_students:
                continue
                
            initial_position = initial_data['position']
            best_face = None
            min_distance = float('inf')
            
            for (x, y, w, h, face_type) in unmatched_faces:
                face_center = (x + w // 2, y + h // 2)
                face_size = max(w, h)
                
                distance = np.sqrt((face_center[0] - initial_position[0])**2 + 
                                 (face_center[1] - initial_position[1])**2)
                
                # Use size similarity
                size_ratio = face_size / initial_data['size']
                size_penalty = abs(1.0 - size_ratio) * 30
                
                total_distance = distance + size_penalty
                
                if total_distance < min_distance and total_distance < 300:  # Even larger threshold
                    min_distance = total_distance
                    best_face = (x, y, w, h, face_type)
            
            if best_face:
                x, y, w, h, face_type = best_face
                face_center = (x + w // 2, y + h // 2)
                face_size = max(w, h)
                
                matched_students[student_id] = {
                    'position': face_center,
                    'size': face_size,
                    'bbox': (x, y, w, h),
                    'type': face_type,
                    'distance': min_distance
                }
                used_students.add(student_id)
                # Remove from unmatched faces
                unmatched_faces.remove(best_face)
        
        # Third pass: create virtual positions for unmatched students
        for student_id, initial_data in self.initial_student_positions.items():
            if student_id in used_students:
                continue
                
            # Use initial position as fallback
            initial_position = initial_data['position']
            matched_students[student_id] = {
                'position': initial_position,
                'size': initial_data['size'],
                'bbox': (initial_position[0] - initial_data['size']//2, 
                        initial_position[1] - initial_data['size']//2, 
                        initial_data['size'], initial_data['size']),
                'type': initial_data['type'],
                'distance': 999,  # High distance indicates virtual position
                'virtual': True
            }
        
        return matched_students, unmatched_faces
    
    def process_frame_with_head_count(self, frame):
        """Process frame with head count and behavioral analysis"""
        start_time = time.time()
        
        # First frame: detect head count
        if not self.first_frame_detected:
            detected_faces = self.detect_head_count_from_first_frame(frame)
            
            # Draw head count visualization
            for i, (x, y, w, h, face_type) in enumerate(detected_faces):
                student_id = f"Student_{i+1}"
                color = (0, 255, 0) if face_type == 'frontal' else (255, 0, 0)
                
                # Draw rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                
                # Draw student ID
                cv2.putText(frame, student_id, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                # Draw face type
                cv2.putText(frame, face_type, (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            
            # Add head count display
            cv2.putText(frame, f"HEAD COUNT: {self.total_students} STUDENTS", 
                       (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
            
            # Add instruction
            cv2.putText(frame, "Press SPACE to continue with behavioral tracking", 
                       (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            return frame
        
        # Subsequent frames: track behaviors
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces, _ = self.student_analysis.detect_faces_improved(frame)
        
        # Match current faces to known students
        matched_students, unmatched_faces = self.match_current_faces_to_students(faces)
        
        # Update behavioral data for matched students
        for student_id, face_data in matched_students.items():
            position = face_data['position']
            face_size = face_data['size']
            face_angle = 0  # Simplified
            
            # Update behavioral data
            self.update_student_behavior(student_id, position, face_size, face_angle)
            
            # Draw tracking visualization
            x, y, w, h = face_data['bbox']
            
            # Determine color based on tracking status
            if face_data.get('virtual', False):
                color = (0, 0, 0)  # Gray for virtual positions
                thickness = 1
            else:
                color = (0, 255, 0)  # Green for tracked
                thickness = 2
            
            # Draw rectangle
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, thickness)
            
            # Draw student ID
            cv2.putText(frame, student_id, (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Draw behavior info if available
            if student_id in self.student_behavior_data:
                behavior_data = self.student_behavior_data[student_id]
                behavior = behavior_data.get('current_behavior', 'unknown')
                attention = behavior_data.get('average_attention_score', 0.0)
                
                # Get behavior color
                behavior_colors = {
                    'attentive': (0, 255, 0),
                    'distracted': (0, 255, 255),
                    'fidgety': (255, 165, 0),
                    'restless': (0, 0, 255),
                    'sleeping': (75, 0, 130),
                    'talking': (255, 0, 255),
                    'writing': (0, 128, 255),
                    'phone_use': (255, 20, 147),
                    'engaged': (255, 215, 0),
                    'confused': (255, 69, 0),
                    'bored': (105, 105, 105),
                    'absent': (128, 128, 128),
                    'reading': (0, 100, 200),
                    'listening': (0, 200, 100),
                    'thinking': (150, 75, 0),
                    'nodding': (0, 150, 150),
                    'shaking_head': (200, 100, 0),
                    'laughing': (255, 100, 100),
                    'yawning': (100, 100, 200),
                    'stretching': (200, 200, 0),
                    'whispering': (150, 0, 150),
                    'doodling': (0, 150, 0),
                    'looking_around': (200, 150, 0),
                    'checking_time': (100, 200, 100),
                    'eating': (200, 100, 200),
                    'packing': (150, 150, 150),
                    'raising_hand': (255, 200, 0),
                    'leaning_forward': (0, 255, 150),
                    'leaning_back': (150, 255, 0),
                    'turning_around': (255, 150, 0),
                    'taking_notes': (0, 200, 255),
                    'standing': (255, 100, 0),
                    'sitting': (100, 200, 100),
                    'walking': (200, 0, 200),
                    'running': (255, 0, 0),
                    'jumping': (255, 255, 0),
                    'crouching': (150, 100, 50),
                    'leaning': (100, 150, 200),
                    'pointing': (255, 150, 0),
                    'clapping': (255, 200, 100),
                    'waving': (200, 255, 100),
                    'thumbs_up': (100, 255, 100),
                    'thumbs_down': (255, 100, 100),
                    'shrugging': (150, 150, 150),
                    'face_palm': (200, 100, 150),
                    'celebrating': (255, 255, 100),
                    'meditating': (100, 100, 255),
                    'dancing': (255, 100, 255),
                    'exercising': (100, 255, 200),
                    'praying': (200, 200, 255)
                }
                
                behavior_color = behavior_colors.get(behavior, color)
                
                # Draw behavior
                cv2.putText(frame, f"{behavior}", (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, behavior_color, 1)
                
                # Draw attention score
                cv2.putText(frame, f"Att: {attention:.2f}", (x, y+h+40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, behavior_color, 1)
            else:
                # Show "Learning" for students without behavior data
                cv2.putText(frame, "Learning", (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        # Draw unmatched faces in red
        for (x, y, w, h, face_type) in unmatched_faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.putText(frame, "UNMATCHED", (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Add head count display
        if self.show_head_count:
            cv2.putText(frame, f"HEAD COUNT: {self.total_students} STUDENTS", 
                       (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            
            tracked_count = len([s for s in matched_students.values() if not s.get('virtual', False)])
            virtual_count = len([s for s in matched_students.values() if s.get('virtual', False)])
            
            cv2.putText(frame, f"TRACKED: {tracked_count}/{self.total_students}", 
                       (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
            
            cv2.putText(frame, f"VIRTUAL: {virtual_count}", 
                       (50, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (128, 128, 128), 2)
            
            # Show behavior count
            behavior_count = len(self.student_behavior_data)
            cv2.putText(frame, f"BEHAVIORS: {behavior_count}", 
                       (50, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 255), 2)
        
        # Update classroom classification
        if self.frame_number - self.last_classification_update >= self.classification_update_interval:
            # Create student positions dictionary for classification
            student_positions = {}
            for student_id, data in self.student_behavior_data.items():
                if 'current_position' in data:
                    student_positions[student_id] = data['current_position']
            
            self.current_classification, self.classification_confidence = self.behavior_analyzer.classify_classroom_type(
                self.student_behavior_data, student_positions
            )
            self.classification_history.append({
                'frame': self.frame_number,
                'classification': self.current_classification,
                'confidence': self.classification_confidence
            })
            self.last_classification_update = self.frame_number
            
            print(f"🏫 Classroom classified as: {self.current_classification.upper()} "
                  f"(confidence: {self.classification_confidence:.1%})")
        
        # Add summary panel
        if self.show_summary_panel and self.student_behavior_data:
            behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
            frame = self.visual_renderer.draw_behavior_summary_panel(
                frame, behavior_summary, self.frame_number
            )
        
        # Add classroom classification display
        if self.current_classification != 'unknown':
            classification_info = self.behavior_analyzer.get_classification_info(self.current_classification)
            frame = self.visual_renderer.draw_classroom_classification(
                frame, self.current_classification, self.classification_confidence, classification_info
            )
            
            # Add video type display
            frame = self.visual_renderer.draw_video_type_display(
                frame, self.current_classification, classification_info, self.frame_number
            )
            
            # Add classification-specific heatmap (use current student positions)
            current_student_positions = {}
            for student_id, data in self.student_behavior_data.items():
                if 'current_position' in data:
                    current_student_positions[student_id] = data['current_position']
            
            frame = self.visual_renderer.draw_classification_heatmap(
                frame, current_student_positions, self.current_classification
            )
        
        # Update performance metrics
        processing_time = time.time() - start_time
        self.processing_times.append(processing_time)
        if len(self.processing_times) > 50:
            self.processing_times.pop(0)
        
        # Update FPS counter
        self.fps_counter += 1
        if self.fps_counter % 30 == 0:
            current_time = time.time()
            fps = 30 / (current_time - self.fps_start_time)
            self.fps_start_time = current_time
            
            tracked_count = len(matched_students)
            print(f"📊 Frame {self.frame_number}: {tracked_count}/{self.total_students} tracked, "
                  f"FPS: {fps:.1f}")
            
            # Show behavior summary
            if self.student_behavior_data:
                behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
                print(f"🧠 Behavior analysis: {behavior_summary['total_students']} students tracked")
        
        self.frame_number += 1
        return frame
    
    def get_head_count_report(self):
        """Generate head count and behavior report"""
        report = f"""
👥 HEAD COUNT & BEHAVIORAL ANALYSIS REPORT
{'='*60}
Total Students Detected: {self.total_students}
Students with Behavior Data: {len(self.student_behavior_data)}

Initial Detection:
"""
        
        for student_id, data in self.initial_student_positions.items():
            position = data['position']
            size = data['size']
            face_type = data['type']
            report += f"  {student_id}: Position({position[0]}, {position[1]}), " \
                     f"Size: {size}px, Type: {face_type}\n"
        
        if self.student_behavior_data:
            behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
            report += f"\nBehavior Distribution:\n"
            for behavior, count in behavior_summary['behavior_counts'].items():
                percentage = behavior_summary['behavior_percentages'][behavior]
                report += f"  {behavior}: {count} students ({percentage:.1f}%)\n"
        
        # Add classroom classification
        report += f"\nClassroom Classification:\n"
        report += f"  Current Type: {self.current_classification.upper()}\n"
        report += f"  Confidence: {self.classification_confidence:.1%}\n"
        
        if self.classification_history:
            report += f"  Classification History:\n"
            for entry in self.classification_history[-5:]:  # Show last 5 classifications
                report += f"    Frame {entry['frame']}: {entry['classification']} " \
                         f"({entry['confidence']:.1%})\n"
        
        # Add video type analysis
        report += f"\nVideo Type Analysis:\n"
        classification_info = self.behavior_analyzer.get_classification_info(self.current_classification)
        report += f"  Video Type: {classification_info['description']}\n"
        report += f"  Characteristics: {', '.join(classification_info['characteristics'])}\n"
        report += f"  Icon: {classification_info['icon']}\n"
        
        # Add video categorization
        video_category = self.categorize_video_type()
        report += f"  Category: {video_category['category']}\n"
        report += f"  Educational Context: {video_category['context']}\n"
        report += f"  Recommended Use: {video_category['recommended_use']}\n"
        
        return report
    
    def categorize_video_type(self):
        """Categorize video type with educational context and recommendations"""
        classification_info = self.behavior_analyzer.get_classification_info(self.current_classification)
        
        video_categories = {
            'lecture': {
                'category': 'Traditional Lecture',
                'context': 'Structured learning environment with teacher-centered instruction',
                'recommended_use': 'Content delivery, explanations, demonstrations',
                'learning_style': 'Visual and auditory learners',
                'engagement_level': 'Moderate to High',
                'interaction_type': 'One-way (teacher to students)'
            },
            'chaos': {
                'category': 'Disorganized Classroom',
                'context': 'Unstructured environment with high student movement and distraction',
                'recommended_use': 'Behavioral analysis, classroom management training',
                'learning_style': 'Kinesthetic learners (if structured)',
                'engagement_level': 'Low to Moderate',
                'interaction_type': 'Multi-directional (uncontrolled)'
            },
            'activity': {
                'category': 'Interactive Learning Activity',
                'context': 'Student-centered learning with hands-on participation',
                'recommended_use': 'Group work, discussions, collaborative learning',
                'learning_style': 'Kinesthetic and social learners',
                'engagement_level': 'High',
                'interaction_type': 'Multi-directional (structured)'
            },
            'unknown': {
                'category': 'Mixed or Transitional State',
                'context': 'Classroom state is changing or unclear',
                'recommended_use': 'Further analysis needed',
                'learning_style': 'Varies',
                'engagement_level': 'Variable',
                'interaction_type': 'Mixed'
            }
        }
        
        return video_categories.get(self.current_classification, video_categories['unknown'])
    
    def get_video_type_summary(self):
        """Get comprehensive video type summary"""
        classification_info = self.behavior_analyzer.get_classification_info(self.current_classification)
        video_category = self.categorize_video_type()
        
        # Load fast tracking data if available
        fast_tracking_data = self.load_fast_tracking_data()
        
        summary = {
            'video_type': self.current_classification.upper(),
            'description': classification_info['description'],
            'icon': classification_info['icon'],
            'color': classification_info['color'],
            'characteristics': classification_info['characteristics'],
            'confidence': self.classification_confidence,
            'category': video_category['category'],
            'context': video_category['context'],
            'recommended_use': video_category['recommended_use'],
            'learning_style': video_category['learning_style'],
            'engagement_level': video_category['engagement_level'],
            'interaction_type': video_category['interaction_type'],
            'total_students': self.total_students,
            'behavior_distribution': self.get_behavior_distribution_summary(),
            'fast_tracking_data': fast_tracking_data
        }
        
        return summary
    
    def get_behavior_distribution_summary(self):
        """Get behavior distribution summary"""
        if not self.student_behavior_data:
            return {}
        
        behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
        return {
            'behavior_counts': behavior_summary['behavior_counts'],
            'behavior_percentages': behavior_summary['behavior_percentages'],
            'most_common_behavior': behavior_summary['most_common_behavior']
        }
    
    def load_fast_tracking_data(self):
        """Load fast tracking data if available"""
        import pickle
        import os
        
        fast_tracking_files = [
            'improved_student_data.pkl',
            'student_data.pkl',
            'behavioral_data_*.pkl'
        ]
        
        fast_tracking_data = {
            'available': False,
            'students_detected': 0,
            'processing_speed': 0,
            'accuracy': 0,
            'session_info': {},
            'attendance_data': {}
        }
        
        # Try to load improved student data
        if os.path.exists('improved_student_data.pkl'):
            try:
                with open('improved_student_data.pkl', 'rb') as f:
                    data = pickle.load(f)
                
                fast_tracking_data['available'] = True
                fast_tracking_data['students_detected'] = len(data.get('students', {}))
                fast_tracking_data['session_info'] = data.get('session_data', {})
                fast_tracking_data['attendance_data'] = data.get('attendance_log', {})
                
                # Calculate processing speed if available
                if 'session_data' in data and 'processing_time' in data['session_data']:
                    processing_time = data['session_data']['processing_time']
                    frames_processed = data['session_data'].get('frames_processed', 1)
                    fast_tracking_data['processing_speed'] = frames_processed / processing_time if processing_time > 0 else 0
                
                # Calculate accuracy if target is available
                target_students = data.get('session_data', {}).get('target_students', 0)
                if target_students > 0:
                    detected = fast_tracking_data['students_detected']
                    difference = abs(target_students - detected)
                    fast_tracking_data['accuracy'] = max(0, 100 - (difference / target_students * 100))
                
            except Exception as e:
                print(f"⚠️  Could not load fast tracking data: {e}")
        
        return fast_tracking_data
    
    def save_head_count_data(self):
        """Save head count and behavioral data"""
        import pickle
        
        data = {
            'total_students': self.total_students,
            'initial_student_positions': self.initial_student_positions,
            'student_behavior_data': self.student_behavior_data,
            'frame_number': self.frame_number,
            'processing_times': self.processing_times,
            'current_classification': self.current_classification,
            'classification_confidence': self.classification_confidence,
            'classification_history': self.classification_history,
            'timestamp': datetime.now()
        }
        
        filename = f"head_count_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"💾 Head count data saved to {filename}")
        return filename

def main():
    """Main function to run head count behavioral system"""
    print("="*70)
    print("👥 HEAD COUNT BEHAVIORAL SYSTEM")
    print("="*70)
    print("First frame head count detection with behavioral tracking...")
    print("="*70)
    
    # Initialize system
    system = HeadCountBehavioralSystem()
    
    # Load video
    video_path = "data/Lecture1.mp4"
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file {video_path} not found")
        return
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Error: Could not open video file")
        return
    
    print(f"✅ Video loaded: {video_path}")
    print("\nControls:")
    print("  ESC - Exit")
    print("  SPACE - Continue after head count detection")
    print("  'r' - Generate head count report")
    print("  'v' - Display video type analysis")
    print("  's' - Save head count data")
    print("\nStarting head count detection...")
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("📹 End of video reached")
                break
            
            # Process frame with head count and behavioral analysis
            output_frame = system.process_frame_with_head_count(frame)
            
            # Display frame
            cv2.imshow("Head Count Behavioral System", output_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(30) & 0xFF
            if key == 27:  # ESC
                break
            elif key == ord(' '):  # SPACE
                if not system.first_frame_detected:
                    print("⏭️  Skipping head count detection, continuing...")
                    system.first_frame_detected = True
                else:
                    print("⏸️  Paused/Resumed")
            elif key == ord('r'):  # 'r'
                report = system.get_head_count_report()
                print(report)
            elif key == ord('v'):  # 'v' for video type
                # Display video type information
                video_summary = system.get_video_type_summary()
                print("\n" + "="*70)
                print("📹 VIDEO TYPE ANALYSIS")
                print("="*70)
                print(f"🎬 Video Type: {video_summary['video_type']} {video_summary['icon']}")
                print(f"📝 Description: {video_summary['description']}")
                print(f"🏷️  Category: {video_summary['category']}")
                print(f"🎯 Educational Context: {video_summary['context']}")
                print(f"💡 Recommended Use: {video_summary['recommended_use']}")
                print(f"👥 Learning Style: {video_summary['learning_style']}")
                print(f"📊 Engagement Level: {video_summary['engagement_level']}")
                print(f"🔄 Interaction Type: {video_summary['interaction_type']}")
                print(f"🎯 Confidence: {video_summary['confidence']:.1%}")
                print(f"👨‍🎓 Total Students: {video_summary['total_students']}")
                print(f"📈 Most Common Behavior: {video_summary['behavior_distribution'].get('most_common_behavior', 'Unknown')}")
                
                # Display fast tracking data if available
                fast_data = video_summary.get('fast_tracking_data', {})
                if fast_data.get('available', False):
                    print(f"\n⚡ FAST TRACKING DATA:")
                    print(f"  🎯 Students Detected: {fast_data['students_detected']}")
                    print(f"  ⚡ Processing Speed: {fast_data['processing_speed']:.1f} FPS")
                    print(f"  📊 Accuracy: {fast_data['accuracy']:.1f}%")
                    
                    session_info = fast_data.get('session_info', {})
                    if session_info:
                        print(f"  📅 Session Duration: {session_info.get('session_duration', 'Unknown')}")
                        print(f"  🎬 Frames Processed: {session_info.get('frames_processed', 'Unknown')}")
                
                print("="*70)
            elif key == ord('s'):  # 's'
                system.save_head_count_data()
            
            frame_count += 1
            
            # Limit processing for demo
            if frame_count >= 1000:
                print("🎯 Reached frame limit (1000), stopping...")
                break
    
    except KeyboardInterrupt:
        print("\n⏹️  Processing interrupted by user")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Final report
        processing_time = time.time() - start_time
        avg_fps = frame_count / processing_time if processing_time > 0 else 0
        
        print(f"\n{'='*70}")
        print("📊 HEAD COUNT BEHAVIORAL ANALYSIS COMPLETE")
        print(f"{'='*70}")
        print(f"Frames processed: {frame_count}")
        print(f"Processing time: {processing_time:.1f} seconds")
        print(f"Average FPS: {avg_fps:.1f}")
        print(f"Total students detected: {system.total_students}")
        print(f"Students with behavior data: {len(system.student_behavior_data)}")
        
        # Generate final report
        final_report = system.get_head_count_report()
        print(final_report)
        
        # Save final data
        system.save_head_count_data()
        
        print("✅ Head count behavioral system completed successfully!")

if __name__ == "__main__":
    main()
